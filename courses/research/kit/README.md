# Research practice kit · Synthetic data · Version 1

All rows and operational results were constructed for learning. They describe no bank, participant or customer. Use copies. Keep confidential material out of this course.

## Reproduce Table 1

Extract the whole kit to a new directory. Run `python3 analyse.py` from there with Python 3.9 or later. The script replaces results.csv on success. Check the terminal for errors before using the output. Compare the result with the model paper. A failed run can leave an old output on disk.

For a spreadsheet, import raw.csv and corrections.csv as separate tables. Check IDs before matching. Remove only the documented repeat of R04. Look up R10 in the correction register and enter 20 in the working copy. Add assisted_min to repair_min per row. Sum the columns. The baseline has no repairs. Count errors using the two flag columns. Compare with the script.

## Dictionary and export log

Each invented case is evaluated twice. EN and AR designate scripted English and Arabic scenarios. Status is the state known at the time. Only credited means confirmed receipt. Sent means dispatched, pending means unresolved, returned means the payment came back. No customer text is stored.

- case_id identifies one pair. R01–R12 should occur exactly once after cleaning.
- template_min and assisted_min include drafting and the author’s initial review. Workflows are alternatives. Times are staff minutes, excluding the independent evaluator.
- template_false and assisted_false equal 1 for an incorrect assurance of receipt, 0 otherwise. Other defects were not scored.
- repair_min is the additional assisted correction effort. Blank means unavailable in this export. Zero means none. All template repairs in this example are zero.
- The export repeated R04 during delivery, with every field identical. R10 was exported before repair was logged. The independent corrections.csv is the final repair register. No other exclusions or imputations are authorised in this exercise.

## Work from signal to release

1. Enter possible changes in watchlist.csv. Use weekly-brief.md and appraisal.md for your weekly update and paper critique. Log each query in searches.csv. Keep separate report and study IDs in evidence.csv.
2. Complete protocol.md before analysing. Use fresh data when evaluating a claim prompted by the exercise.
3. Keep an audit log in changes.csv. Follow the instructions above to rebuild the exhibit.
4. Fill white-paper.md. Try the questions in review.csv. Compare with the worked course paper after writing.
5. Use release.csv to track exact versions and scope. Only the appropriate institutional process can authorise publication. Record updates and corrections in changes.csv.

The example rows illustrate how to fill the templates. Replace them in a working copy. Verify spreadsheet imports and keep untrusted source text as plain text.
