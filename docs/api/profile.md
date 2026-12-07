# Profile API

All paths use `/api/v1/` and require HTTPS outside local development.
Run `python manage.py migrate` before enabling token authentication.
Login and registration require a CSRF cookie and header: first call
`GET auth/csrf/`, then send `csrftoken` as `X-CSRFToken`. Both responses
include a `token` field. Native clients store it securely and send
`Authorization: Token <token>` on authenticated requests. Browser clients use
the HttpOnly `swapify_token` cookie and must send a CSRF header on writes.
Existing Django session clients remain supported. Logout revokes the token;
DRF uses one token per user, so logout invalidates other token clients too.
Tokens do not expire automatically.

| Method | Path | Description |
| --- | --- | --- |
| GET | `auth/csrf/` | Set a CSRF cookie. |
| POST | `auth/register/` | Register with `username`, `name`, `password1`, `password2`, and `community_agreement`; logs the user in. |
| POST | `auth/login/` | Log in using `username` and `password`. |
| POST | `auth/logout/` | Revoke the token and end the current session. |
| GET, PATCH | `profile/me/` | Read or update `display_name`, `bio`, and `preferences`. |
| GET | `profiles/{username}/` | Read an active user's public profile. |
| POST | `profile/me/photo/` | Upload `new_profile_picture` as multipart form data. |
| POST | `locations/resolve/` | Resolve `latitude` and `longitude` to area fields and a signed location token. |
| PUT | `profile/me/location/` | Save `district`, `city`, `province`, and optionally `location_token`. |
| POST | `profile/me/onboarding/{step}/` | Save onboarding step 1, 2, or 3. |

Steps accept the same fields as the web forms: step 1 accepts `display_name`,
`bio`, and optional `new_profile_picture`; step 2 accepts location fields,
optional `location_token`, and required `location_agreement`; step 3 accepts
`preferences` and marks onboarding complete. Completing earlier steps is not
tracked as a prerequisite, matching the current web flow. The photo endpoint
accepts JPG, PNG, or WebP up to 5 MB and requires Cloudinary configuration.

Location tokens are bound to the user and expire after 30 minutes. When area
fields are entered manually, changing them clears any previously saved exact
coordinates. Exact coordinates are not included in profile responses.
