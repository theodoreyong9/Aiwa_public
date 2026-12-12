# Aiwa

**Contexting is the new messaging.**

Aiwa is a voice agent that works for you across your own GitHub, and lets everyone who meets you work with their own AI. You stop sending
messages: you give a context (who you are, what you offer, what you ask). The other person activates their own AI on it, with themselves,
whenever they want. What comes back is a new context, sealed for you and kept in your own GitHub. No server of ours holds it.

- **Interviews, support, sales, without a platform.** A candidate, a customer or a buyer comes with their own AI. You make a key or a link;
  only a sealed result reaches you. Free for the visitor (their own engine, public files), or carried by your phone with a portage (your
  engine, private repositories readable, the guest only gets answers) with a length of conversation and a number of days you choose.
- **The prompter.** In a call (normal, WhatsApp or Telegram) it whispers the answer in your ear, from the tags you picked. An interpreter link
  lets each person speak their own language.
- **A page that adapts to who looks.** Your profile is a website that carries your context; the visitor's AI adapts it on their own phone.
  Tags decide what is seen: what is in Candidate or Support & Sales can be worked by a visitor's AI, what is Personal only leaves by a link you build.
- **Relations and the World.** The people you keep (their GitHub name is a tag) and the profiles around you or in your network.
- **Value without a chain.** A wallet, shares, transfers and smart contracts, in a protocol with no global state: see the
  [yellow paper](docs/yellow-paper.md).
- **Yours.** What you make lives in your own GitHub account, in a few repositories with one job each (profile, data, interviews, candidates,
  portage, clients). Any AI as the brain, any MCP service as a tool.

The site: [theodoreyong9.github.io/Aiwa_public](https://theodoreyong9.github.io/Aiwa_public/) (home, product, architecture).

## Install

Download **Aiwa.apk** from the [latest release](https://github.com/theodoreyong9/Aiwa_public/releases/tag/android-latest) on your
Android phone and open it. A newer build installs over the previous one, and the application keeps itself up to date. Desktop builds
(Windows, macOS, Linux) are in the same release.

## What is here

This repository is what Aiwa is served from. The source of the application is private.

- **The application**: the release `android-latest`.
- **The site** (`site/`): the pages above, published by the workflow `pages.yml`.
- **The yellow paper** (`docs/yellow-paper.md`): the specification of the value protocol; `docs/mandates.md` describes the mandates an agent can be given.
- **The skills** (`skills/`): what a Claude session opened by Aiwa reads before it works. `skills/instructions/SKILL.md` holds the rules of
  every session and points to one skill per kind of file.
- **The kit** (`skills/kit/`): free music, footage and 3D assets with their licences, measured design references, the video tools, and
  `phone-views`, which runs the real application in an emulator and records what it shows. The catalogues are extended every week by the
  workflows of this repository.

## How the application gets here

The workflow [Release](.github/workflows/release.yml) builds the application from the private source and publishes the APK as the
release `android-latest`. It runs every hour and publishes only when the source has changed. It reads the source with the repository secret
`AIWA_SOURCE_TOKEN`: a fine-grained token limited to reading the contents of the source repository.
