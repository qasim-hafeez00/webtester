When the username or slug in the URL does not exist (for example an article that was just deleted, or a user who changed their username), these endpoints return HTTP 500 instead of 404:

| Request | Response |
|---|---|
| `POST /api/profiles/:username/follow` | 500 |
| `DELETE /api/profiles/:username/follow` | 500 |
| `POST /api/articles/:slug/favorite` | 500 |
| `DELETE /api/articles/:slug/favorite` | 500 |
| `POST /api/articles/:slug/comments` | 500 |

For the same missing resources, `GET /api/profiles/:username` returns 404 `{}` and `GET /api/articles/:slug` returns 404 `{"errors":{"article":["not found"]}}`.

The 500 responses also send Prisma's internal error text to the client, for example:

```
"\nInvalid `prisma.user.update()` invocation:\n\n\nAn operation failed because it depends on one or more records that were required but not found. ..."
"Argument data.article.connect of type ArticleWhereUniqueInput needs at least one argument.\n"
```

### Steps to reproduce

On `master` (30b68e1), logged in as any user:

```sh
curl -i -X POST http://localhost:3000/api/profiles/no-such-user/follow -H "Authorization: Token $TOKEN"
curl -i -X POST http://localhost:3000/api/articles/no-such-slug/favorite -H "Authorization: Token $TOKEN"
curl -i -X POST http://localhost:3000/api/articles/no-such-slug/comments -H "Authorization: Token $TOKEN" \
     -H "Content-Type: application/json" -d '{"comment":{"body":"hello"}}'
```

### Cause

- `followUser` / `unfollowUser` (`src/app/routes/profile/profile.service.ts`) and `favoriteArticle` / `unfavoriteArticle` (`src/app/routes/article/article.service.ts`) call `prisma.*.update({ where: { username } })` / `({ where: { slug } })`, which throws when no row matches.
- `addComment` looks the article up with `findUnique`, then connects `id: article?.id` without checking for `null`.
- The error handler in `src/main.ts` sends every error without an `errorCode` as a 500 with `err.message`.

### Suggested fix

Look the record up first and throw `new HttpException(404, ...)`, as `getProfile` and `getArticle` already do, or map Prisma's `P2025` error to 404 in the error handler. A related small point: `GET /api/articles/no-such-slug/comments` currently returns 200 `{}`.
