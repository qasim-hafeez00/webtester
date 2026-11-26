`updateUser` (`src/app/routes/auth/auth.service.ts`) only writes fields that are truthy:

```ts
...(image ? { image } : {}),
...(bio ? { bio } : {}),
```

so an empty or null value is ignored and the old value stays. Once a bio or profile image is set, there is no way to remove it. Both columns are nullable in the Prisma schema (`bio String?`, `image String?`).

### Steps to reproduce

On `master` (30b68e1):

```sh
curl -X PUT http://localhost:3000/api/user -H "Authorization: Token $TOKEN" \
     -H "Content-Type: application/json" -d '{"user":{"bio":"old bio","image":"https://example.com/a.png"}}'
curl -X PUT http://localhost:3000/api/user -H "Authorization: Token $TOKEN" \
     -H "Content-Type: application/json" -d '{"user":{"bio":"","image":""}}'
```

The second response (and the same with `null`) still contains `"bio":"old bio"` and the old image.

### Expected

An empty or `null` value clears the field, for example by checking `bio !== undefined` instead of truthiness.
