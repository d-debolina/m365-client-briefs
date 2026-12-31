# LATCH findings (fictional app)

Vault model: access policies (legacy)

- **inline-secret** `ConnectionStrings__Db`: secret stored as a plain app setting
- **inline-secret** `Smtp__Password`: secret stored as a plain app setting
- **pinned-version** `Jwt__SigningKey`: Key Vault reference pins a version, so rotation won't reach the app
- **smtp-basic-auth** `Smtp__*`: SMTP AUTH with a password: move to Microsoft Graph sendMail with an app identity

RBAC plan: 4 assignments, 1 removed.
Rotation plan: 6 secrets, all tested on the test copy first.
