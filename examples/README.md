# Try PersianBridge AI

From the repository root, using Python 3.10 or newer:

```sh
python -m unittest discover -v
python audit_csv.py examples/sample.csv report.csv
python search_glossary.py invoice
python persianbridge.py 'يك كتاب'
```

Expected batch result: two flagged rows (a numerical discrepancy and an empty target). The report contains row numbers and warnings only. The example is synthetic.

Please report actual usability problems through GitHub Issues, including Python version, expected behavior and a synthetic reproduction. Never upload confidential client data.
