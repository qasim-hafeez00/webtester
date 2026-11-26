Registering with a username or email that is already used returns 422 (`checkUserUniqueness` in `createUser`):

```
{"errors":{"username":["has already been taken"]}}
```

Updating the current user (`PUT /api/user`) to a username or email that another account already uses returns HTTP 500 instead, with Prisma's internal message in the body:

```
"\nInvalid `prisma.user.update()` invocation:\n\n\nUnique constraint failed on the fields: (`username`)"
```

### Steps to reproduce

On `master` (30b68e1):

1. Register user `a` and user `b`.
2. As `b`:

```sh
curl -i -X PUT http://localhost:3000/api/user -H "Authorization: Token $TOKEN_B" \
     -H "Content-Type: application/json" -d '{"user":{"username":"a"}}'
```

Same result for `{"user":{"email":"<a's email>"}}`.

### Expected

422 with the same "has already been taken" error as registration.

### Cause

`updateUser` in `src/app/routes/auth/auth.service.ts` has no uniqueness check, so the Prisma unique-constraint error (`P2002`) reaches the generic error handler.
