"""Write demo_files/flight_cancellation.pdf, a one-page text PDF.

The sample is committed; this script only exists so it can be reproduced.
It writes the PDF by hand so it needs no extra dependency.
"""

from pathlib import Path

LINES = [
    "Airline: SkyLark Air",
    "Booking reference QX7PLM",
    "Itinerary: Boston (BOS) to Denver (DEN), departing 2026-10-03",
    "Fare paid: $412.60",
    "",
    "Flight SL 218 was cancelled that morning. The next seat offered left two days later.",
    "I declined the rebooking and asked for a refund to my card on 2026-10-04.",
    "",
    "Email from the airline, received three weeks later:",
    "Your refund request has been denied. A travel credit has been issued instead.",
]

OUT = Path(__file__).resolve().parents[1] / "demo_files" / "flight_cancellation.pdf"


def _escape(text: str) -> str:
    return text.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")


def build() -> bytes:
    ops = ["BT", "/F1 11 Tf", "14 TL", "72 740 Td"]
    for line in LINES:
        ops.append(f"({_escape(line)}) Tj T*")
    ops.append("ET")
    stream = "\n".join(ops).encode("latin-1")

    objects = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] "
        b"/Resources << /Font << /F1 4 0 R >> >> /Contents 5 0 R >>",
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
        b"<< /Length %d >>\nstream\n" % len(stream) + stream + b"\nendstream",
    ]
    out = bytearray(b"%PDF-1.4\n")
    offsets = []
    for number, body in enumerate(objects, start=1):
        offsets.append(len(out))
        out += b"%d 0 obj\n" % number + body + b"\nendobj\n"
    xref = len(out)
    out += b"xref\n0 %d\n0000000000 65535 f \n" % (len(objects) + 1)
    for offset in offsets:
        out += b"%010d 00000 n \n" % offset
    out += b"trailer\n<< /Size %d /Root 1 0 R >>\nstartxref\n%d\n%%%%EOF\n" % (len(objects) + 1, xref)
    return bytes(out)


if __name__ == "__main__":
    OUT.write_bytes(build())
    print(f"wrote {OUT}")
