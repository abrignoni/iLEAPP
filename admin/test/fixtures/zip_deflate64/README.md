# deflate64.zip

A zip whose two members are Deflate64 (zip method 9), the method KAPE triage zips use.
Python cannot write it, so it was made with 7-Zip 26.02 (`7zz a -tzip -mm=Deflate64 -mx=9`).
The contents are synthetic and are rebuilt by `test_seeker_zip_deflate64.py`:

- `C/Windows/System32/config/SOFTWARE`: 40,000 seeded random bytes, 1,000 zero bytes, then the
  same 40,000 bytes again. The repeat is 41,000 bytes back, past Deflate's 32 KiB window and
  inside Deflate64's 64 KiB one, so the stream uses a distance only Deflate64 has.
- `C/Windows/notes.txt`: one line of text repeated 400 times.
