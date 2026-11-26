# Conduit backend: issue drafts (D67)

Target: github.com/gothinkster/node-express-realworld-example-app (default branch `master`, HEAD `30b68e1`, the commit we
run). Code references are to that commit. Status: drafts; each is posted only after the live check on a clean
instance (faults off) fills in the "Observed" lines. No tool or project name in the reports (double-anonymous paper).

---

## Issue 1

**Title:** Following, favoriting or commenting on a missing profile/article returns 500 instead of 404

**Body:**

When the username or slug in the URL does not exist (for example an article that was deleted, or a user who changed
their username), these endpoints return HTTP 500 instead of 404:

| Request | Observed |
|---|---|
| `POST /api/profiles/:username/follow` | 500 (OBSERVED) |
| `DELETE /api/profiles/:username/follow` | 500 (OBSERVED) |
| `POST /api/articles/:slug/favorite` | 500 (OBSERVED) |
| `DELETE /api/articles/:slug/favorite` | 500 (OBSERVED) |
| `POST /api/articles/:slug/comments` | 500 (OBSERVED) |

`GET /api/profiles/:username` for the same missing user correctly returns 404.

**Steps to reproduce** (logged in, `TOKEN` from `POST /api/users/login`):

```
curl -i -X POST   http://localhost:3000/api/profiles/no-such-user/follow  -H "Authorization: Token $TOKEN"
curl -i -X POST   http://localhost:3000/api/articles/no-such-slug/favorite -H "Authorization: Token $TOKEN"
curl -i -X POST   http://localhost:3000/api/articles/no-such-slug/comments -H "Authorization: Token $TOKEN" \
     -H "Content-Type: application/json" -d '{"comment":{"body":"hello"}}'
```

**Cause:** `followUser`/`unfollowUser` (`profile.service.ts`) and `favoriteArticle`/`unfavoriteArticle`
(`article.service.ts`) call `prisma.*.update({ where: { username | slug } })`, which throws Prisma's
`RecordNotFound` (P2025) when no row matches. `addComment` looks the article up with `findUnique` but then connects
`id: article?.id` (undefined) without a null check. The error handler in `main.ts` sends any error without an
`errorCode` as 500.

**Suggested fix:** look the record up first and throw `new HttpException(404, {})` as `getProfile` does, or map
Prisma's P2025 to 404 in the error handler.

---

## Issue 2

**Title:** PUT /api/user returns 500 when the new username or email is already taken

**Body:**

Registering with a taken username or email returns 422 with `{"errors":{"email":["has already been taken"]}}`
(`checkUserUniqueness` in `createUser`). Updating the current user to a username or email that another account
already uses returns HTTP 500 instead (OBSERVED), because `updateUser` (`auth.service.ts`) has no uniqueness check and
the Prisma unique-constraint error (P2002) reaches the error handler.

**Steps to reproduce:** register users `a` and `b`; log in as `b`;

```
curl -i -X PUT http://localhost:3000/api/user -H "Authorization: Token $TOKEN_B" \
     -H "Content-Type: application/json" -d '{"user":{"username":"a"}}'
```

**Expected:** 422 with the same "has already been taken" error as registration.

---

## Issue 3

**Title:** PUT /api/user stores untrimmed passwords, so a password with spaces locks the user out

**Body:**

`login` and `createUser` trim the password (`userPayload.password?.trim()`), but `updateUser` hashes the password
exactly as sent. A password changed to `"  secret  "` is stored with the spaces, and every later login trims the input
to `"secret"`, so the comparison never matches. A password of only spaces is accepted by the update and then rejected at
login as blank. Either way the user can no longer log in (OBSERVED).

The same function also accepts a username or email of only spaces, which registration rejects as blank (OBSERVED),
and no endpoint checks the email format (registration accepts `"not-an-email"`, OBSERVED).

**Steps to reproduce:**

```
curl -X PUT http://localhost:3000/api/user -H "Authorization: Token $TOKEN" \
     -H "Content-Type: application/json" -d '{"user":{"password":"  secret  "}}'
curl -i -X POST http://localhost:3000/api/users/login -H "Content-Type: application/json" \
     -d '{"user":{"email":"<email>","password":"  secret  "}}'      # 422/403: cannot log in any more
```

**Expected:** `updateUser` applies the same trimming and blank checks as `createUser` (and an email format check
in both).

---

## Issue 4

**Title:** Bio and image cannot be cleared with PUT /api/user

**Body:**

`updateUser` only writes fields that are truthy (`...(bio ? { bio } : {})`, same for `image`), so sending
`"bio": ""` or `"image": ""` (or `null`) leaves the old value in place (OBSERVED). There is no way to remove a
bio or a profile image once set.

**Steps to reproduce:** set a bio, then

```
curl -X PUT http://localhost:3000/api/user -H "Authorization: Token $TOKEN" \
     -H "Content-Type: application/json" -d '{"user":{"bio":""}}'
```

The response still contains the old bio.

**Expected:** an empty or null value clears the field (`bio` and `image` are nullable in the schema).
