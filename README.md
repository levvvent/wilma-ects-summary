# wilma credits

Small script that adds up the credits (op) of your Wilma courses.
Takes course codes from the trays page and credits from the choices page.

## setup

```
pip install requests beautifulsoup4
python wilma_credits.py
```

First run asks for your login, Wilma ID (the `!123456` part of the URL) and your school's Wilma URL. Then it asks for your password.
Your details go in `~/.wilma_config.json` and the session cookie goes in `~/.wilma_session.json`, so after that you usually won't need to log in again.

## notes

- Your password is never saved. The session cookie is, but it's basically as good as your password, so keep that file to yourself.
- Typed something wrong at the first run? Delete `~/.wilma_config.json` and run it again.
- If a course shows up under "no credits for", it wasn't on the choices page, or its credits cell was empty.
- Wilma can change its HTML whenever they want. If it suddenly breaks, that's probably the reason.
