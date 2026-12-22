# Security and data handling

Use a private channel to reach a repository maintainer about sensitive findings. If GitHub private vulnerability reporting is enabled, use **Security → Report a vulnerability**. Share the affected revision, expected behavior, observed impact and a minimal example using invented data. Keep credentials, session cookies, personal records and submitted source code out of reports.

## Running an instance

- Generate a separate SECRET_KEY per environment. Supply production credentials through the host's secret settings. Keep the development .env file outside version control.
- Use HTTPS and set PRODUCTION=true in production so Flask marks the session cookie Secure. Keep database certificate and hostname checks enabled.
- Use a dedicated database account with the permissions described in the README. Test changes in a disposable database.
- Treat filenames as personal data. Choose neutral names for demos. Review database backups and host logs when setting a retention policy.
- Keep Flask-WTF protection on forms that change state. Include a hidden csrf_token for ordinary HTML forms. See the [Flask-WTF guide](https://flask-wtf.readthedocs.io/en/1.2.x/csrf/).
- If a credential is accidentally published, revoke or rotate it at the provider first. Check prior revisions and logs before sharing a cleaned copy.
