# Deployment

## Local container

```sh
cp .env.example .env
docker compose up --build
```

Compose binds the workspace to loopback, persists SQLite in a named volume and checks `/healthz`. Start with disabled market access until a provider is configured.

## GitHub Actions and hosted instance

The [workflow](../.github/workflows/test.yml) installs dependencies, runs tests and a desktop/mobile browser check, and builds the container. On successfully verified pushes to `main`, it smoke-tests the release container and uploads a zipped Docker image as an Actions artifact. Download and unzip the artifact, then load it with `docker load -i clarivest-image.tar.gz`. Set repository variable `ENABLE_GHCR=true` once package-publish access is available to also push SHA and `main` tags to GitHub Container Registry.

Configure an image-backed host such as Render to use `ghcr.io/xstranger-7/waves-p:main`. Attach a persistent disk at `/data` writable by UID 10001, configure container port 8000 and `/healthz`, and terminate TLS at the host. Protect the image registry if private and configure the corresponding registry credential on the host. Reference immutable SHA tags to roll back.

For a public instance, configure `PUBLIC_MODE=true`, `APP_ORIGIN=https://your-host.example`, `REQUIRE_ACCOUNT=true`, `COOKIE_SECURE=true`, `MARKET_PROVIDER=gateway`, `MARKET_DATA_PERMISSION=licensed`, gateway URL and gateway token. The application refuses startup if required public settings are absent. Keep provider and model credentials out of commits and logs. Add an explicit enrollment policy and arrange SQLite backups, retention and restoration before accepting real users. Run a single application replica per database file.

Once the host, registry publish access and licensed credentials are ready, add `DEPLOY_HOOK` as a repository secret and set repository variable `ENABLE_DEPLOYMENT=true`. CI requests deployment only after publishing the tested image. Set the host to use the same tested image tag. Verify the hosted health check, account creation and login, provider quotes, official citation, a full model debate, ledger write and paper mark using a test account.

- [GitHub image publication](https://docs.github.com/en/actions/tutorials/publish-packages/publish-docker-images)
- [Render image-backed deployment](https://render.com/docs/deploying-an-image)
- [Render deploy hooks](https://render.com/docs/deploy-hooks)

