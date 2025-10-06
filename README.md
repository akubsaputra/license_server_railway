# Indotex License Server (Railway) - READY TO DEPLOY

This package contains a small Flask license server and a simple GUI client example.

## How to deploy to Railway
1. Create a GitHub repo and push this folder's contents.
2. Go to https://railway.app and create a new project → Deploy from GitHub.
3. Railway will build and run the `Procfile` command: `web: python license_server.py`.
4. After deploy, set the LICENSE_SERVER URL in your GUI client to the Railway URL (example used in gui_client.py).

## Endpoints
- `GET /` - healthcheck
- `POST /login` - {"username","password","device"} -> login & register device
- `GET /admin/list` - list users
- `POST /admin/create` - create user {username,password,max_devices,expires}
- `DELETE /admin/delete/<username>` - delete user

Note: This example stores user data in `users.json` on disk (not persistent if using ephemeral storage). For production, connect to a persistent DB.