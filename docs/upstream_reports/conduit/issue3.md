`createUser` and `login` trim the password (`password?.trim()`), but `updateUser` hashes the new password exactly as sent. After changing the password to a value with leading or trailing spaces, the user cannot log in any more:

| Step | Response |
|---|---|
| `PUT /api/user` with `{"user":{"password":"  secret  "}}` | 200 |
| login with `"  secret  "` | 403 `{"errors":{"email or password":["is invalid"]}}` |
| login with `"secret"` | 403 |
| login with the old password | 403 |

`login` trims the input to `"secret"`, which never matches the stored hash of `"  secret  "`. A password of only spaces is also accepted by the update (200), after which login answers 422 `{"errors":{"password":["can't be blank"]}}`. Either way the account is locked out.

The same function also accepts values that registration rejects:

- username or email of only spaces: `PUT /api/user` with `{"user":{"username":"   ","email":"  "}}` returns 200 and stores them (registration answers 422 "can't be blank");
- no endpoint checks the email format: `POST /api/users` with `"email":"not-an-email"` returns 201.

### Steps to reproduce

On `master` (30b68e1), logged in as a fresh user:

```sh
curl -X PUT http://localhost:3000/api/user -H "Authorization: Token $TOKEN" \
     -H "Content-Type: application/json" -d '{"user":{"password":"  secret  "}}'
curl -i -X POST http://localhost:3000/api/users/login -H "Content-Type: application/json" \
     -d '{"user":{"email":"<email>","password":"  secret  "}}'
```

### Expected

`updateUser` applies the same trimming and blank checks as `createUser`, and both check the email format.
