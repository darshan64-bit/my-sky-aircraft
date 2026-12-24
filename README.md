# My Sky aircraft list

Registration and type of about 458,000 aircraft, found by the code that each aircraft sends by radio.

The list is made for small computers like a Raspberry Pi. It is cut into about 980 small files, so a program
only fetches the few kilobytes it needs and does not have to save anything.

## How to use it

Take the first three characters of the code. The aircraft with the code `3C4B21` is in `aircraft/3C4.csv`:

https://raw.githubusercontent.com/darshan64-bit/my-sky-aircraft/main/aircraft/3C4.csv

```
icao,registration,type
3C4B21,D-ABYA,B748
```

| Column | What it is |
|---|---|
| `icao` | The code of the aircraft: 6 characters, 0 to 9 and A to F. Each file is sorted by it |
| `registration` | What is painted on the aircraft. Empty when it is not known |
| `type` | The ICAO code of the type: `B748` is a Boeing 747-8. Empty when it is not known |

- If there is no such file, no known aircraft has a code that begins like this.
- The files change once a week, so please keep an answer for a day instead of asking again.

## Where it comes from

The data is from the [Mictronics aircraft database](https://github.com/Mictronics/aircraft-database). Every Monday,
GitHub runs [update.py](update.py). It takes the newest version and keeps only the code, the registration and the type.

There are no owners, no flights and no places in this list, and nothing in it comes from a receiver.

Is something wrong or missing? Please tell the Mictronics project. The correction then arrives here by itself.

Do not use this list for navigation or safety.

## Licence

- **The list:** [Open Data Commons Attribution License (ODC-By) 1.0](LICENSE), like the original. If you use it,
  please name the source, for example: "Contains information from the Mictronics aircraft database, which is made
  available under the ODC Attribution License."
- **The script and the workflow:** [MIT](https://opensource.org/license/mit), Copyright (c) 2026 darshan64-bit

Made for [My Sky](https://github.com/darshan64-bit/my-sky), a website for your own ADS-B receiver.
