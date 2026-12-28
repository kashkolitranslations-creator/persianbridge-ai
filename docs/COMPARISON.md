# Which checker catches a changed field?

An English message in django-allauth contains no variable, but its Persian translation adds a literal email field. PersianBridge flags it and [the validation layer reproduces it](CASE.md). We also found the reverse situation. Babel caught a renamed precision field that PersianBridge missed. This led to a change in both the browser and Python matcher.

| Test | Babel 2.17.0 and 2.19.0 | Previous CLI | Updated CLI |
| --- | --- | --- | --- |
| django-allauth 65.23.4 Persian catalogue | Clear | Flagged | Flagged |
| Temporary one-message correction | Clear | Clear | Clear |
| Matching named string field | Clear | Clear | Clear |
| Renamed named string field | Flagged | Flagged | Flagged |
| Matching decimal field | Clear | Clear | Clear |
| Renamed decimal field | Flagged | Clear | Flagged |

The decimal change replaces `%(amount).2f` with `%(fee).2f`. Both versions of Babel gave the same results. We counted messages with errors from Babel Catalog.check() and compared them with PersianBridge structural findings. Their units differ, so this table reports whether any problem was detected. The original PersianBridge pass checked 387 pairs and flagged one. The four controls are generated single-entry PO files marked python-format. This small comparison does not rank general accuracy.

## Reproduce

Use Python 3.12 in a fresh virtual environment, Git history and a trusted checkout. The runner checks the installed Persian catalogue against its pinned SHA-256 and only changes a temporary copy. The optional argument runs code from the indicated local checkout. Use the recorded revision.

~~~sh
python -m pip install Babel==2.19.0 polib==1.2.0 django-allauth==65.23.4 Django==5.2.20
git worktree add --detach ../pb-previous 4524e67628a52b4eaeacb1b047157d609233847c
python tools/compare_babel.py ../pb-previous/catalog.py
python tools/compare_babel.py
python tools/reproduce_allauth.py
python -m pip install Babel==2.17.0
python tools/compare_babel.py
python tools/compare_babel.py ../pb-previous/catalog.py
git worktree remove ../pb-previous
~~~

The [larger browser set](../data/README.md) shows additional limits. To compare it against the previous implementation, run the following before removing the worktree.

~~~sh
node browser_benchmark.cjs ../pb-previous/review.html data/persian-challenges.csv
node browser_benchmark.cjs review.html data/persian-challenges.csv
~~~

The browser went from 400 to 450 flagged changes in 500 deliberately altered translations. All 500 matching controls stayed clear. The 50 missed changes were all substitutions of destinations.
