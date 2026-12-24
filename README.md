# ansible-system_fstab

[![Galaxy Role](https://img.shields.io/badge/galaxy-system_fstab-purple?style=flat)](https://galaxy.ansible.com/lotusnoir/system_fstab)
[![Version](https://img.shields.io/github/release/lotusnoir/ansible-system_fstab.svg)](https://github.com/lotusnoir/ansible-system_fstab/releases/latest)
[![GitHub repo size](https://img.shields.io/github/repo-size/lotusnoir/ansible-system_fstab?color=orange&style=flat)](https://galaxy.ansible.com/lotusnoir/system_fstab)
[![downloads](https://img.shields.io/ansible/role/d/lotusnoir/system_fstab)](https://galaxy.ansible.com/lotusnoir/system_fstab)
[![License](https://img.shields.io/badge/license-Apache--2.0-brightgreen?style=flat)](https://opensource.org/licenses/Apache-2.0)

<!-- START doctoc generated TOC please keep comment here to allow auto update -->
<!-- DON'T EDIT THIS SECTION, INSTEAD RE-RUN doctoc TO UPDATE -->

<!-- END doctoc generated TOC please keep comment here to allow auto update -->

## Description

Configures /etc/fstab declaratively: reuses and reparses the existing file by default (or rebuilds a base from ansible_facts.mounts facts as a fallback), merges it with explicit overrides (add, modify or remove entries by mountpoint), validates the result with findmnt before writing, and reloads systemd units afterwards. With default variables, the role reproduces the existing /etc/fstab as-is (no functional change) unless fstab_overrides is set.

Supports Ubuntu (jammy, noble, resolute), Debian (bullseye, bookworm, trixie) and RedHat/Rocky/OracleLinux (8, 9, 10). The role is skipped entirely inside containers (docker, podman, lxc, or any virtualization type listed in fstab_skip_virtualization_types) since a managed /etc/fstab has no meaning there — mounts are handled by the container runtime, not the kernel at boot. The flow, orchestrated by run.yml: (1) parse.yml reads and parses the existing /etc/fstab into a list of dicts (skipped if fstab_reuse_existing is false), (2) fallback.yml rebuilds a base entry list from ansible_facts.mounts facts if no usable existing file was found and fstab_fallback_to_ansible_mounts is true, (3) merge.yml merges that base list with fstab_overrides (merge key: path), fills in safe defaults for missing fields, and validates every final entry has all required keys and a non-empty path, (4) deploy.yml refuses to write an empty fstab (safety guard), templates the final file, validates it with findmnt --verify before committing, and notifies a systemd daemon-reload.

## Requirements

none

## Supported platforms

| OS | Versions |
|----|----------|
| Ubuntu | jammy, noble, resolute |
| Debian | bullseye, bookworm, trixie |
| Rocky | 8, 9, 10 |
| OracleLinux | 8, 9, 10 |
| RedHat | 8, 9, 10 |

## Benchmark

Mean time spent in the role during its CI tests, in a container. The second run has nothing to change.

| Distribution | First run | Second run | Tests |
|--------------|----------:|-----------:|------:|
| debian11 | 4.1 s | 6.6 s | 1 |
| debian12 | 17.9 s | 12.4 s | 1 |
| debian13 | 18.7 s | 12.3 s | 1 |
| oraclelinux10 | 3.6 s | 3.4 s | 1 |
| oraclelinux8 | 13.1 s | 12.1 s | 1 |
| oraclelinux9 | 18.5 s | 15.0 s | 1 |
| redhat10 | 3.9 s | 2.8 s | 1 |
| redhat8 | 18.0 s | 13.4 s | 1 |
| redhat9 | 18.0 s | 14.7 s | 1 |
| rocky10 | 3.2 s | 3.5 s | 1 |
| rocky8 | 17.3 s | 8.2 s | 1 |
| rocky9 | 18.1 s | 14.6 s | 1 |
| ubuntu22 | 19.3 s | 13.8 s | 1 |
| ubuntu24 | 16.5 s | 14.6 s | 1 |
| ubuntu26 | 18.9 s | 15.0 s | 1 |
| **Mean** | **13.9 s** | **10.8 s** | 15 |

## Role variables

See [variables](/defaults/main.yml) for the full list with raw defaults.

### Source of entries

| Variable | Default | Description |
|----------|---------|--------------|
| `fstab_reuse_existing` | `true` | If true, the existing /etc/fstab (or fstab_dest) is read and parsed as the base entry list before applying overrides. If false, parsing is skipped entirely and the base list is empty (then filled via fallback or overrides only). |
| `fstab_fallback_to_ansible_mounts` | `true` | If true, and no existing fstab was found (or fstab_reuse_existing is false), the base entry list is rebuilt from the ansible_facts.mounts facts instead of staying empty. The active swaps are added; bind mounts, snaps and removable media are left out: declare the bind mounts in fstab_overrides. Less reliable than a real fstab (options/dump/passno are approximated) — a warning is emitted when this path is used. |

### Overrides

| Variable | Default | Description |
|----------|---------|--------------|
| `fstab_overrides` | `[]` | List of dicts to add, modify or remove fstab entries, merged into the base list by the 'path' key (mountpoint). Possible fields: src, path (required), fstype, opts, dump, passno, state (set to absent to remove an entry). Any field omitted on an existing entry keeps its current value; on a brand-new entry, missing fields default to fstype=auto, opts=defaults, dump=0, passno=0. |

### Output

| Variable | Default | Description |
|----------|---------|--------------|
| `fstab_dest` | `/etc/fstab` | Target file path — overridable mainly for testing purposes; in real deployments this should stay /etc/fstab. |
| `fstab_backup` | `true` | If true, keeps a timestamped backup of the previous file before overwriting (ansible.builtin.template backup option). |
| `fstab_sort_by_path` | `true` | If true, sorts the final entries by mountpoint (path) before templating — for a stable, readable file regardless of override/merge order. |
| `fstab_validate` | `true` | Check the file with findmnt --verify before writing it. Set it to false when a disk declared with nofail is absent: findmnt refuses the file in this case. |

### Container safety

| Variable | Default | Description |
|----------|---------|--------------|
| `fstab_skip_virtualization_types` | `[docker, podman, lxc, container]` | List of ansible_facts.virtualization_type values for which the entire role is skipped — a managed /etc/fstab has no meaning in these contexts since mounts are handled by the container runtime, not the kernel at boot. |

fstab_required_keys (vars/main.yml, internal): list of keys every final merged entry must contain (src, path, fstype, opts, dump, passno) — checked by an assert in merge.yml. Not meant to be overridden; it documents the contract enforced by the merge logic rather than configuring role behavior.

### Notes

> Idempotent by design: with default variables (fstab_reuse_existing: true, fstab_overrides: []), the role reparses the existing /etc/fstab and rewrites an equivalent file — re-running produces no functional change beyond formatting/sorting, and the handler only fires when the templated content actually differs.
>
> Safety guard: deploy.yml refuses to write an empty final entries list (ansible.builtin.fail) — this prevents accidentally wiping /etc/fstab and breaking filesystem mounts on next reboot, which would otherwise happen silently if fstab_reuse_existing/fstab_overrides/ansible_facts.mounts all end up producing no entries.
>
> validate: "findmnt --verify --tab-file %s" runs on the templated file before it replaces /etc/fstab — a malformed fstab (bad syntax, unknown fstype, duplicate mountpoint) is caught before being committed, unlike roles where no such check exists.
>
> Overrides use 'path' (mountpoint) as the merge key, not 'src' (device/source) — two different source devices mounted at the same mountpoint will collide and merge into one entry; reusing the same mountpoint across fstab_overrides entries is how you modify an existing line.
>
> Relies on two custom Jinja filters not part of ansible.builtin: parse_fstab (parses raw /etc/fstab content into a list of dicts) and combine_by_key (merges two lists of dicts by a given key) and mounts_facts_to_entries (converts ansible_facts.mounts into fstab-like entries) — check the role's filter_plugins/ for their implementation and keep them in sync if the fstab format assumptions change.
>
> The role entirely skips itself (both the mount logic and any warning) when ansible_facts.virtualization_type is in fstab_skip_virtualization_types — no fstab-related output at all appears in container-based CI/test runs, by design.
>

## Generated files layout

```text
/etc/fstab                              (or fstab_dest, always unless skipped in a container)
/etc/fstab.<timestamp>~                 (backup, when fstab_backup is true)
/var/cache/ansible/<role_name>          (success run flag, when success_run_flag is true)

```

## Tags

| Tag | Scope |
|-----|-------|
| `always` | Entire role (check.yml, install.yml dispatch, success run flag) — no granular tags defined in this role. |

## Handlers

| Handler | Description |
|---------|--------------|
| `Systemd daemon-reload` | Runs systemctl daemon-reload — notified whenever the templated /etc/fstab content changes, so systemd's auto-generated .mount units stay in sync with the new file without requiring a reboot. |

## Examples

Default behavior: reparse and reproduce the existing /etc/fstab as-is, with validation and backup, but no functional change.

```yaml
---
- hosts: system_fstab
  become: true
  become_method: sudo
  gather_facts: true
  roles:
    - role: ansible-system_fstab # or lotusnoir.base.system_fstab
  vars: {}
```

Add a new filesystem entry on top of the existing fstab, without touching any other line.

```yaml
---
- hosts: system_fstab
  become: true
  become_method: sudo
  gather_facts: true
  roles:
    - role: ansible-system_fstab # or lotusnoir.base.system_fstab
  vars:
    fstab_overrides:
      - src: "/dev/sdb1"
        path: "/data"
        fstype: "ext4"
        opts: "defaults,noatime"
        dump: 0
        passno: 2
```

Change the mount options of an already-existing entry (matched by mountpoint) without needing to redeclare src/fstype.

```yaml
---
- hosts: system_fstab
  become: true
  become_method: sudo
  gather_facts: true
  roles:
    - role: ansible-system_fstab # or lotusnoir.base.system_fstab
  vars:
    fstab_overrides:
      - path: "/var/log"
        opts: "defaults,nodev,nosuid,noexec"
```

Remove an existing fstab entry by mountpoint.

```yaml
---
- hosts: system_fstab
  become: true
  become_method: sudo
  gather_facts: true
  roles:
    - role: ansible-system_fstab # or lotusnoir.base.system_fstab
  vars:
    fstab_overrides:
      - path: "/mnt/legacy"
        state: absent
```

Ignore any existing /etc/fstab content and rebuild entries purely from the live ansible_facts.mounts facts (e.g. to normalize a drifted fstab to match actual current mounts).

```yaml
---
- hosts: system_fstab
  become: true
  become_method: sudo
  gather_facts: true
  roles:
    - role: ansible-system_fstab # or lotusnoir.base.system_fstab
  vars:
    fstab_reuse_existing: false
    fstab_fallback_to_ansible_mounts: true
```

## License

This project is licensed under Apache License. See [LICENSE](/LICENSE) for more details.

## Author Information

- [Philippe LEAL](https://github.com/lotusnoir)
