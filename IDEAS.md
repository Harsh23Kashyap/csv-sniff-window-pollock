# Ideas

## Candidates

1. Sniff window: rerun PyCsv with `csv.Sniffer` on the first 1,024 bytes, as in the Python 3.10 documentation's Sniffer example, against the paper's whole-file sniff, paired per file. Cost: two arms of about 13 minutes each. Chosen.
2. Python version drift: rerun the paper's exact PyCsv configuration on Python 3.10.20, 3.13 and 3.14 and count files whose output changes. Cheap, but answers a maintenance question rather than one about the benchmark's design.
3. Oracle dialect: pass the true dialect from each file's parameters JSON instead of sniffing, to bound how much of PyCsv's loss is detection rather than parsing. Useful as a secondary ceiling; it is not a configuration anyone can use on unknown files.
4. Two pollutions per file: compose pairs of the paper's single pollutions and test whether score losses add up. This is the paper's own stated future work (Section 6), but the generator needs adapting and pairs grow quadratically; it does not fit the quick time box.

## Novelty check

Not searched (quick depth). The closest paper met in the reading is CleverCSV (van den Burg, Nazábal and Sutton, "Wrangling Messy CSV Files by Detecting Row and Type Patterns", Data Mining and Knowledge Discovery 33(6), 1799 to 1820, 2019, cited as reference [35] in the Pollock paper). The Pollock paper reports from it that the Python csv parser failed to detect the correct dialect in 36% of non-standard files out of 8k (p. 1870). It evaluates dialect detection on its own corpus; whether anyone has measured the sniffer's sample size on Pollock is unknown.

## Chosen hypothesis

Mechanism: `csv.Sniffer` picks the delimiter and quote character from character-frequency consistency across the lines it sees. Pollock's row pollutions break one row at a random position. With a 1,024-byte window the sniffer sees the header and about 3 data rows; the polluted row is outside that window for most row-level files, and for file-level pollutions the window sees the same change as the whole file. A shorter window also gives the sniffer fewer lines to break ties with.

Hypothesis (two-sided): the 1,024-byte window changes the detected dialect on some files, and every nonzero per-file score difference occurs on a file whose dialect changed. Outcomes that can be told apart:
- prefix better: mean paired difference above 0 with the 95% interval excluding 0 and at least 10 discordant files; expected if whole-file sniffing is confused by polluted rows that a prefix never sees.
- prefix worse: the same with the interval below 0; expected if 4 lines are too few for the sniffer to settle the quote character or delimiter.
- tie: the interval inside plus or minus 0.02 points.
