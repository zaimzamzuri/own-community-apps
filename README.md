# Project OWN community apps

Docker app templates for [Project OWN (Open Web Node)](https://github.com/zaimzamzuri/project-own), added by its community. They appear on the panel's **Apps** page under **Community apps**, next to Project OWN's own catalogue. Browse them at **https://zaimzamzuri.github.io/own-community-apps/**.

Project OWN hasn't checked these the way it checks its own catalogue, so they install as **your own apps**. Before one runs, Docker Compose reads it on your server and Project OWN holds it to strict rules (below). Every app gets its own address with HTTPS, listens only inside the server, and is backed up like any other app.

## Add an app

Open a pull request with a folder `apps/NAME/` (lowercase letters, digits and `-`) holding two files.

**`app.json`**, what it is:

```json
{
  "title": "Memos",
  "description": "A private, lightweight place for notes, with Markdown, tags and a timeline.",
  "category": "Productivity",
  "homepage": "https://usememos.com",
  "service": "memos",
  "port": 5230,
  "memoryMb": 40,
  "diskMb": 100,
  "after": "Open it and sign up: the first account becomes the admin.",
  "folders": {"data": 1000}
}
```

- `service` and `port`: the service that serves the web page, and its port **inside** the container. Project OWN publishes it on 127.0.0.1 behind the app's site.
- `folders` (optional): folders inside the app's folder to create first, with the user ID to own them, for images that don't run as root.
- `after` (optional): what to do once it's running, in a sentence or two.

**`compose.yaml`**, how it runs:

```yaml
services:
  memos:
    image: neosmemo/memos:26.11.3
    restart: unless-stopped
    volumes: ["./data:/var/opt/memos"]
```

## The rules

Project OWN refuses, on the server, any app that:

- builds an image (use published images, **pinned to a version**, never `latest`);
- asks for `privileged`, added capabilities (`cap_add`), `devices`, the host network, the host's processes or IPC, another runtime, `sysctls`, or a relaxed `security_opt`;
- mounts anything from outside its own folder (use `./data`-style paths or named volumes), or the Docker socket;
- uses external networks or volumes, or volume driver options.

It also drops any `ports:` (Project OWN publishes the web port itself) and `container_name:`. CI here checks the same rules, then **starts every app** and waits until it answers on its port, so a template that doesn't start can't be merged.

Keep data in folders under `./`, so it's in the app's backups. Prefer images that set up a first user on the first visit; if one ships with a default password, say so in `after`.

## Licence

The templates are under the MIT License. The apps themselves are under their own licences.
