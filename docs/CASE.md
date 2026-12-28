# When a variable appears in the translated message

**What happened.** In django-allauth 65.23.4, one Persian validation message displayed a literal `%(email)s` field. The corresponding English message contains no field. PersianBridge reported a placeholder mismatch on the second eligible pair of the installed Persian catalogue.

[Source entry](https://github.com/pennersr/django-allauth/blob/e1661f5ad56f7ee0d529ae70136e1a3e49f4c8e3/allauth/locale/fa/LC_MESSAGES/django.po#L25-L27) · [Test harness](../tools/reproduce_allauth.py) · [Catalogue measurements](CATALOG_RESULTS.md)

## Reproduce locally

Use an isolated Python 3.12 environment at the root of this checkout. The first command installs the test environment. The second command runs offline.

```sh
python -m pip install Django==5.2.20 django-allauth==65.23.4 polib==1.2.0
python tools/reproduce_allauth.py
```

The script checks the installed catalogue checksum, compares source and translation, and calls the account adapter's `validation_error("cannot_remove_primary_email")` in English and Persian. It then compiles a single translated message change into a temporary locale override and repeats the test in a fresh process. The installed catalogue stays unchanged.

| Measurement | Installed translation | Temporary correction |
| --- | --- | --- |
| PersianBridge warnings across 387 pairs | 1 | 0 |
| Literal email field in rendered Persian validation message | Present | Absent |
| English message | Original | Unchanged |

The 387 pairs include 383 singular translations and four forms of two plural entries. Earlier singular-only results used 383 pairs. The revised Persian wording tested locally was **نمی‌توانید نشانی ایمیل اصلی خود را حذف کنید.**

This reproduces the message returned by the validation layer. No account was accessed and no email was removed. A full browser journey, effects in other versions, deployment by users, upstream acceptance and endorsement remain unverified. Do not change the separate message whose English original does include the email field.
