""" The page of the LEAPPs website with every artifact and the images it was tried on. """

from leapp_functions import leapp

# The page takes the name of the LEAPP in lower case: ileapp, aleapp, rleapp, vleapp or dleapp
CATALOG_WEBSITE = f"https://leapps.org/artifacts?tool={leapp.name.lower()}"
CATALOG_TEXT = "Artifacts and test images"


def catalog_note(version):
    """ The line beside the link. version says which version the reader has at hand. """
    return (f"On leapps.org, about the newest code: {version} may differ. "
            "Needs a network connection.")
