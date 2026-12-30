# Percent fields in gettext catalogues · experimental

This change applies to PO entries explicitly marked c-format or python-format. It checks percent conversions, including dynamic widths, named keys and repeated arguments. Anonymous arguments keep their order. Fully indexed or named fields can move. An escaped percent pair consumes no argument. A percent_field_review warning asks a reviewer to check the formatting contract. Differences in harmless styling can also trigger review. The recogniser covers a subset of each language and does not execute format strings.

## What changed since 0.5.0

On the [original development fixtures](five.md), the stable version separated 18 of 24 pairs. The preview separated 24 of 24 with no warnings on the 24 controls. We used these same cases to design the change. This is a regression check and cannot estimate performance on new data. The six repaired cases cover hexadecimal, character, dynamic width and scientific notation in C, and renamed Python mapping keys with repr and ASCII conversions. The five external tools were not rerun.

## Repeat locally

From a trusted preview checkout with Python 3.10 or later, run the following in a clean virtual environment.

~~~sh
python -m pip install --require-hashes -r requirements-po.txt
python -m unittest -v test_percent_po test_integrity test_gnu_digits
~~~

For an independent test, create a fictional example outside this set. Record your expected result before running pb-check on it. Report the preview commit, PO flag, tool version, expected and actual result, and a minimal synthetic example in [Issues](https://github.com/kashkolitranslations-creator/persianbridge-ai/issues). Please omit client data, actual work files and private paths.

## Public catalogue replay

We matched all 280 [catalogues by digest](rtl-results.csv) and ran the stable and preview scanners with both GNU digits and RTL enabled. The first preview added nine warnings. All nine retained their conversion arguments and changed a local display flag (one octal, two floating-point percentages and six general-format messages). In GNU mode the new check now ignores the I display flag for these three conversions. This adjustment does not certify that a particular runtime supports the flag.

After the adjustment the full CLI returned identical findings across 103,833 eligible pairs, with 1,314 flagged rows in each version. This includes generic placeholder warnings outside the narrower 825-record [Observatory study](observatory.md). The replay showed no additional confirmed defects. It checks regression risk on a development sample and provides no evidence of deployment.
