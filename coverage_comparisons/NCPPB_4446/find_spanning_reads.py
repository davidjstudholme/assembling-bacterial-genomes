import sys
import re

START = 2572499
END = 2590722
FLANK = 2000

counts = {
    "left_junction": 0,
    "right_junction": 0,
    "entire_region": 0
}

print(
    "read_id",
    "alignment_start",
    "alignment_end",
    "mapq",
    "strand",
    "largest_deletion",
    "category",
    "cigar",
    sep="\t"
)

for line in sys.stdin:
    if line.startswith("@"):
        continue

    f = line.rstrip("\n").split("\t")

    name = f[0]
    flag = int(f[1])
    pos = int(f[3])
    mapq = int(f[4])
    cigar = f[5]

    ops = [
        (int(n), op)
        for n, op in re.findall(r"(\d+)([MIDNSHP=X])", cigar)
    ]

    ref_length = sum(
        n for n, op in ops if op in "MDN=X"
    )

    aln_end = pos + ref_length - 1

    max_deletion = max(
        (n for n, op in ops if op in "DN"),
        default=0
    )

    # Reject alignments containing large deletions
    # or reference skips.
    if max_deletion >= 500:
        continue

    strand = "-" if flag & 16 else "+"

    categories = []

    if pos <= START - FLANK and aln_end >= START + FLANK - 1:
        categories.append("left_junction")

    if pos <= END - FLANK + 1 and aln_end >= END + FLANK:
        categories.append("right_junction")

    if pos <= START - FLANK and aln_end >= END + FLANK:
        categories.append("entire_region")

    for category in categories:
        counts[category] += 1

    if categories:
        print(
            name, pos, aln_end, mapq, strand,
            max_deletion, ",".join(categories),
            cigar, sep="\t"
        )

for category, count in counts.items():
    print(f"{category}: {count}", file=sys.stderr)
