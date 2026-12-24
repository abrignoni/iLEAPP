# pylint: skip-file
# Vendored third-party code (blackboxprotobuf 1.0.1) - kept as released,
# except for the changes marked LEAPP below.
"""Module for encoding and decoding length delimited fields"""
import copy
import sys

from google.protobuf.internal import wire_format, encoder, decoder

import scripts.blackboxprotobuf.lib.types
from scripts.blackboxprotobuf.lib.types import varint

# LEAPP addition: bound on speculative "is this bytes field a nested message?"
# decoding. decode_guess tries the message interpretation first and falls back
# to bytes on failure. A blob whose bytes re-parse as valid messages at many
# offsets makes that speculation combinatorial: a 7.7 KB Google Maps cache blob
# was observed running 3.4 million decode_message calls in 15 seconds (healthy
# blobs of the same file type need a few hundred to a few thousand) and hanging
# an entire run for 90+ minutes. Upstream (bbpb master, checked 2026-08-11)
# threads a depth parameter through these functions but never enforces it.
#
# The counters reset at every public entry (interface.decode_message). When the
# budget or depth limit is hit, decode_guess stops speculating and returns the
# bytes fallback - the same result a failed guess already produces - so the
# decode completes and typedef-driven fields are unaffected. budget_exceeded
# is left set for callers that want to log the degradation.
GUESS_WORK_BUDGET = 250000  # decode_message calls allowed per top-level decode
GUESS_DEPTH_LIMIT = 100     # nested speculative decodes allowed

_work_count = 0
_guess_depth = 0
budget_exceeded = False


def reset_guess_budget():
    """Reset the speculation counters. Called at each public decode entry."""
    global _work_count, _guess_depth, budget_exceeded
    _work_count = 0
    _guess_depth = 0
    budget_exceeded = False


def decode_guess(buf, pos):
    """Try to decode as an empty message first, then just do as bytes
       Returns the value + the type"""
    global _guess_depth, budget_exceeded
    if _work_count > GUESS_WORK_BUDGET or _guess_depth >= GUESS_DEPTH_LIMIT:
        budget_exceeded = True
        return decode_bytes(buf, pos), 'bytes'
    _guess_depth += 1
    try:
        return decode_lendelim_message(buf, {}, pos), 'message'
    except Exception as exc:
        return decode_bytes(buf, pos), 'bytes'
    finally:
        _guess_depth -= 1


def encode_bytes(value):
    """Encode varint length followed by the string"""
    if isinstance(value, str):
        value = bytearray(value, 'utf-8')
    else:
        value = bytearray(value)
    encoded_length = varint.encode_varint(len(value))
    return encoded_length + value

# LEAPP addition: the length is read as a signed varint. A negative one moves
# the read position back, so decode_message could read the same fields forever.
def _decode_length(value, pos):
    """Decode varint for length and reject a negative one"""
    length, pos = varint.decode_varint(value, pos)
    if length < 0:
        raise decoder._DecodeError("Negative Field Length")
    return length, pos

def decode_bytes(value, pos):
    """Decode varint for length and then the bytes"""
    length, pos = _decode_length(value, pos)
    end = pos+length
    return value[pos:end], end

def decode_str(value, pos):
    """Decode varint for length and then the string"""
    length, pos = _decode_length(value, pos)
    end = pos+length
    return value[pos:end].decode('utf-8', 'backslashreplace'), end


def encode_message(data, typedef, group=False):
    """Encode a Python dictionary representing a protobuf message
       data - Python dictionary mapping field numbers to values
       typedef - Type information including field number, field name and field type
       This will throw an exception if an unkown value is used as a key
    """
    output = bytearray()

    for field_number, value in data.items():
        # Get the field number convert it as necessary
        alt_field_number = None
        if isinstance(field_number, str):
            if '-' in field_number:
                field_number, alt_field_number = field_number.split('-')
            for number, info in typedef.items():
                if info['name'] == field_number and field_number != '':
                    field_number = number
                    break
        else:
            field_number = str(field_number)

        if field_number not in typedef:
            raise ValueError('Provided field name/number %s is not valid'
                             % (field_number))

        field_typedef = typedef[field_number]

        # Get encoder
        if 'type' not in field_typedef:
            raise ValueError('Field %s does not have a defined type' % field_number)

        field_type = field_typedef['type']

        field_encoder = None
        if field_type == 'message':
            innertypedef = None
            # Check for a defined message type
            if alt_field_number is not None:
                if alt_field_number not in field_typedef['alt_typedefs']:
                    raise ValueError(
                        'Provided alt field name/number %s is not valid for field_number %s'
                        % (alt_field_number, field_number))
                innertypedef = field_typedef['alt_typedefs'][alt_field_number]
            elif 'message_typedef' in field_typedef:
                # "Anonymous" inner message
                # Required to have a 'message_typedef'
                if 'message_typedef' not in field_typedef:
                    raise ValueError('Could not find type definition for message field: %s'
                                     % field_number)
                innertypedef = field_typedef['message_typedef']
            else:
                if field_typedef['message_type_name'] not in scripts.blackboxprotobuf.lib.known_messages:
                    raise ValueError('Message type (%s) has not been defined'
                                     % field_typedef['message_type_name'])
                innertypedef = field_typedef['message_type_name']

            field_encoder = lambda data: encode_lendelim_message(data, innertypedef)
        elif field_type == 'group':
            innertypedef = None
            # Check for a defined group type
            if 'group_typedef' not in field_typedef:
                raise ValueError('Could not find type definition for group field: %s'
                                 % field_number)
            innertypedef = field_typedef['group_typedef']

            field_encoder = lambda data: encode_group(data, innertypedef, field_number)
        else:
            if field_type not in scripts.blackboxprotobuf.lib.types.encoders:
                raise ValueError('Unknown type: %s' % field_type)
            field_encoder = scripts.blackboxprotobuf.lib.types.encoders[field_type]
            if field_encoder is None:
                raise ValueError('Encoder not implemented: %s' % field_type)


        # Encode the tag
        tag = encoder.TagBytes(int(field_number), scripts.blackboxprotobuf.lib.types.wiretypes[field_type])

        try:
            # Handle repeated values
            if isinstance(value, list) and not field_type.startswith('packed_'):
                for repeated in  value:
                    output += tag
                    output += field_encoder(repeated)
            else:
                output += tag
                output += field_encoder(value)
        except Exception as exc:
            raise ValueError(
                   'Error attempting to encode "%s" as %s: %s'
                   % (value, field_type, exc), sys.exc_info()[2])

    return output

def decode_message(buf, typedef=None, pos=0, end=None, group=False):
    """Decode a protobuf message with no length delimiter"""
    # LEAPP addition: count decoding work so decode_guess can stop speculating
    # on pathological self-similar blobs (see note above decode_guess).
    global _work_count
    _work_count += 1

    if end is None:
        end = len(buf)

    if typedef is None:
        typedef = {}
    else:
        # Don't want to accidentally modify the original
        typedef = copy.deepcopy(typedef)

    output = {}

    while pos < end:
        # Read in a field
        tag, pos = decoder._DecodeVarint(buf, pos)
        try:
            field_number, wire_type = wire_format.UnpackTag(tag)
        except Exception as exc:
            raise (ValueError,
                   'Could not read valid tag at pos %d. Ensure it is a valid protobuf message: %s'
                   % (pos-len(tag), exc), sys.exc_info()[2])

        # Convert to str
        field_number = str(field_number)
        orig_field_number = field_number

        field_typedef = None
        if field_number in typedef:
            field_typedef = typedef[field_number]
        else:
            field_typedef = {}
            field_typedef['type'] = scripts.blackboxprotobuf.lib.types.wire_type_defaults[wire_type]

        field_type = field_typedef['type']

        # If field_type is None, its either an unsupported wire type, length delim or group
        # length delim we have to try and decode first
        field_out = None
        if field_type is None:
            if wire_type == wire_format.WIRETYPE_LENGTH_DELIMITED:
                out, field_type = decode_guess(buf, pos)
                if field_type == 'message':
                    field_out, message_typedef, pos = out
                    field_typedef['message_typedef'] = message_typedef
                else:
                    field_out, pos = out
            elif  wire_type == wire_format.WIRETYPE_END_GROUP:
                # TODO Should probably match the field_number to START_GROUP
                if not group:
                    raise ValueError("Found END_GROUP before START_GROUP")
                # exit out
                return output, typedef, pos
            else:
                raise ValueError("Could not find default type for wiretype: %d" % wire_type)
        else:
            if field_type == 'message':
                #TODO probably big enough to factor out
                message_typedef = None
                # Check for a anonymous type
                if 'message_typedef' in field_typedef:
                    message_typedef = field_typedef['message_typedef']
                # Check for type defined by message type name
                elif 'message_type_name' in field_typedef:
                    message_typedef = scripts.blackboxprotobuf.lib.types.messages[
                        field_typedef['message_type_name']]

                try:
                    field_out, message_typedef, pos = decode_lendelim_message(
                        buf, message_typedef, pos)
                    # Save type definition
                    field_typedef['message_typedef'] = message_typedef
                except Exception as exc:
                    # If this is the root message just fail
                    if pos == 0:
                        raise exc

                if field_out is None and 'alt_typedefs' in field_typedef:
                    # check for an alternative type definition
                    for alt_field_number, alt_typedef in field_typedef['alt_typedefs'].items():
                        try:
                            field_out, message_typedef, pos = decode_lendelim_message(
                                buf, alt_typedef, pos)
                        except Exception as exc:
                            pass

                        if field_out is not None:
                            # Found working typedef
                            field_typedef['alt_typedefs'][alt_field_number] = message_typedef
                            field_number = field_number + "-" + alt_field_number
                            break

                if field_out is None:
                    # Still no typedef, try anonymous, and let the error propogate if it fails
                    field_out, message_typedef, pos = decode_lendelim_message(buf, {}, pos)
                    if 'alt_typedefs' in field_typedef:
                        # get the next higher alt field number
                        # LEAPP fix: upstream 1.0.1 misspells field_typedef here as
                        # field_tyepdef, so this branch raises NameError instead of
                        # recording the anonymous typedef. It only runs when a field
                        # already has alt_typedefs and then needs another one, which is
                        # why it survived upstream. Observed aborting biomeProactiveMail
                        # on an iOS 26.2.1 full filesystem extraction.
                        alt_field_number = str(
                            max(map(int, field_typedef['alt_typedefs'].keys()))
                            + 1)
                    else:
                        field_typedef['alt_typedefs'] = {}
                        alt_field_number = '1'

                    field_typedef['alt_typedefs'][alt_field_number] = message_typedef
                    field_number = field_number + "-" + alt_field_number
            elif field_type == 'group':
                group_typedef = None
                # Check for a anonymous type
                if 'group_typedef' in field_typedef:
                    group_typedef = field_typedef['group_typedef']
                field_out, group_typedef, pos = decode_group(buf, group_typedef, pos)
                # Save type definition
                field_typedef['group_typedef'] = group_typedef
            else:
                # Verify wiretype matches
                if scripts.blackboxprotobuf.lib.types.wiretypes[field_type] != wire_type:
                    raise ValueError("Invalid wiretype for field number %s. %s is not wiretype %s"
                                     % (field_number, field_type, wire_type))

                # Simple type, just look up the decoder
                field_out, pos = scripts.blackboxprotobuf.lib.types.decoders[field_type](buf, pos)
        field_typedef['type'] = field_type
        if 'name' not in field_typedef:
            field_typedef['name'] = ''

        field_key = field_number
        if '-' not in field_number  and 'name' in field_typedef and field_typedef['name'] != '':
            field_key = field_typedef['name']
        # Deal with repeats
        if field_key in output:
            if isinstance(field_out, list):
                if isinstance(output[field_number], list):
                    output[field_key] += field_out
                else:
                    output[field_key] = field_out.append(output[field_key])
            else:
                if isinstance(output[field_number], list):
                    output[field_key].append(field_out)
                else:
                    output[field_key] = [output[field_key], field_out]
        else:
            output[field_key] = field_out
            typedef[orig_field_number] = field_typedef
    if pos > end:
        raise decoder._DecodeError("Invalid Message Length")
    # Should never hit here as a group
    if group:
        raise ValueError("Got START_GROUP with no END_GROUP.")
    return output, typedef, pos

def encode_lendelim_message(data, typedef):
    """Encode the length before the message"""
    message_out = encode_message(data, typedef)
    length = varint.encode_varint(len(message_out))
    return length + message_out

def decode_lendelim_message(buf, typedef=None, pos=0):
    """Read in the length and use it as the end"""
    length, pos = varint.decode_varint(buf, pos)
    ret = decode_message(buf, typedef, pos, pos+length)
    return ret

# Not actually length delim, but we're hijacking the methods anyway
def encode_group(value, typedef, field_number):
    """Encode a protobuf group type"""
    # Message will take care of the start tag
    # Need to add the end_tag
    output = encode_message(value, typedef, group=True)
    end_tag = encoder.TagBytes(int(field_number), wire_format.WIRETYPE_END_GROUP)
    output.append(end_tag)
    return output

def decode_group(buf, typedef=None, pos=0, end=None):
    """Decode a protobuf group type"""
    return decode_message(buf, typedef, pos, end, group=True)

def generate_packed_encoder(wrapped_encoder):
    """Generate an encoder for a packed type from the base type encoder"""
    def length_wrapper(values):
        """Encode repeat values and prefix with the length"""
        output = bytearray()
        for value in values:
            output += wrapped_encoder(value)
        length = varint.encode_varint(len(output))
        return length + output
    return length_wrapper

def generate_packed_decoder(wrapped_decoder):
    """Generate an decoder for a packer type from a base type decoder"""
    def length_wrapper(buf, pos):
        """Decode repeat values prefixed with the length"""
        length, pos = varint.decode_varint(buf, pos)
        end = pos+length
        output = []
        while pos < end:
            value, pos = wrapped_decoder(buf, pos)
            output.append(value)
        if pos > end:
            raise decoder._DecodeError("Invalid Packed Field Length")
        return output, pos
    return length_wrapper
