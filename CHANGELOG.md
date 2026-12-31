# Changelog

Every commit adds one entry here, newest first: a heading with the subject of the commit, and what changed for the reader, in a few words. Several commits of one day share a date. The notes of each release are taken from this file.

## 2026-12-31

### Remove the Chapters page and the DRAFT marks, and simplify the Appendices page

- The "Chapters" divider page before the Introduction is gone.
- The "Appendices" page is a centred title with a page number, as in volume 2.
- The DRAFT watermark and the DRAFT tag on the front cover are switched off.

### Show the whole frame of the pictures in the e-books

- In the EPUB and the MOBI, the pictures of the cipher modes (Figure 52) are no longer cut off on the right.

### Publish the book as PDF, EPUB and MOBI, and start this changelog (`5d6215e`)

- GitHub builds the book on each push to `main` and publishes the three files as a release. The version is the date and the build number, such as `2026-12-31b1`.
- New e-book versions with the same numbers, links, drawings and coloured code as the PDF: `build-ebooks.sh` and the folder `ebook/`.
- Every commit needs an entry in this file. A git hook and a check on GitHub look for it.
- `main.pdf` is no longer in the repository: the releases have it.

### Apply the editorial audit, change the licence and tidy the front matter (`b23d769`)

- The whole volume was read from cover to cover: about 200 long sentences split, 59 figures, tables and listings that the text never mentioned now introduced, and wrong or outdated facts corrected (among them the Java updates that changed the crypto policy, and RFC 9846, which replaces RFC 8446).
- Programs repaired: the OCSP client checks the certificate asked for, the times and the responder's certificate; the EST server refuses a bad signature and a name that is not the device's; the pinning, padding, provider and inventory examples are more exact. The TLS tutorial no longer shows the store password in the process list.
- The programs were run again, and their printed output agrees with the runs.
- The licence is now CC BY-NC 4.0 (it was MIT).
- The Introduction, every chapter and every appendix start on a right page. The lists of figures, tables and listings are gone, the space between paragraphs is the same on every page, and the numbers in the table of contents no longer touch the titles.

## 2026-12-22

### Introduction and Conclusion: the notes are now a series of three volumes (`fca1496`)

- The Introduction and the Conclusion present the notes as volume 1 of three.

## 2026-12-21

### Add an Introduction, a Conclusion and separator pages; fix links and Figure 83 (`e924f68`)

- The Introduction explains why the notes exist and how they were written, and credits the reference book.
- Four links that had moved are updated, and the inputs of the HKDF figure are aligned.

### Add a migration plan to the Overview and fill Further Reading gaps (`de61dc0`)

- How to plan the move to post-quantum cryptography, with an inventory program for Java Flight Recorder and an order of work.

### Add the Certification Requests and Certificate Management chapter (`ffa87bf`)

- Chapter 12: PKCS #10, CRMF, CMP, CMC, SCEP, EST, and requests for post-quantum keys.

### Add the Certificate Revocation and Certification Paths chapter (`2042b3c`)

- Chapter 11: CRLs, OCSP and stapling, revocation on the Web today, and the CertPath API.

## 2026-12-20

### Add the Key and Certificate Storage chapter and a post-quantum TLS appendix (`4eacb96`)

- Chapter 10: the `KeyStore` API, `keytool`, the inside of PKCS #12 and BCFKS files, and the stores of TLS.
- Appendix D: a Spring Boot server and client over mutual TLS 1.3, with X25519MLKEM768 and with ML-DSA certificates.

### Add the X.509 Certificates and Attribute Certificates chapter (`3c4ee88`)

- Chapter 9: certificates, extensions and chains, ACME, pinning, attribute certificates, and post-quantum certificates.

## 2026-12-18

### Redesign the front and back covers (`9547b3d`)

- Both covers are drawn in one style.

### Add a back cover (`621ae7c`)

- The back cover lists the chapters.

### Add the Key Transport, Key Agreement and Key Exchange chapter (`881de67`)

- Chapter 8: RSA key transport and OAEP, KEMs, Diffie-Hellman schemes and MQV, and ML-KEM with its hybrids.
- Figures and tables no longer appear in the middle of a listing.

## 2026-12-17

### Explain the post-quantum algorithms in more depth, with diagrams (`29bcece`)

- New explanations and figures for Shor, Grover, Ascon, ML-KEM, ML-DSA, Falcon, LM-OTS and FORS, and PKCS #1 v1.5 in depth.

## 2026-12-16

### Add the built PDF with every chapter (`95eb811`)

- The PDF is in the repository.

### Add the Digital Signatures chapter and post-quantum cryptography (`9c0b239`)

- Chapter 7: DSA, ECDSA, EdDSA, RSA, national standards and post-quantum signatures.
- Every chapter has a section on post-quantum cryptography.

## 2026-12-15

### Add the Password-Based Key Generation and Key Splitting chapter (`c6c3be2`)

- Chapter 6: PBKDF2, scrypt, Argon2 and bcrypt, password-based encryption, and Shamir's secret sharing.

### Add the Authenticated Modes, Key Wrapping and SealedObject chapter (`446a853`)

- Chapter 5: GCM, ChaCha20-Poly1305, CCM, EAX, OCB and GCM-SIV, AES key wrap, and `SealedObject`.

## 2026-12-11

### Add the Message Digests chapter, a Merkle tree appendix and page numbering (`3d1aca3`)

- Chapter 4: SHA-2, SHA-3, HMAC, key derivation and XOFs, with the algorithms step by step.
- Appendix C: Merkle trees.

## 2026-12-09

### Add the Block and Stream Ciphers chapter (`f43f842`)

- Chapter 3: AES, Triple-DES, the block cipher modes, ChaCha20, and padding oracles.

## 2026-12-08

### Finish the overview chapter and add installation appendices (`b7ef425`)

- Chapter 2 is complete, with a section on entropy. Appendices A and B: installing Bouncy Castle, and troubleshooting.

## 2026-12-07

### Add first draft of the Java security overview chapter (`f23850c`)

- Chapter 2: the provider architecture of the JCA, and the APIs of Bouncy Castle.

### Initial commit: Java security study notes (`da70c58`)

- Chapter 1: ASN.1 and its encoding rules.
