# -*- coding: utf-8 -*-
"""Filtres Ansible : parsing de /etc/fstab et conversion depuis ansible_mounts."""

from __future__ import annotations


def parse_fstab(content):
    """Parse le contenu texte d'un fichier fstab en liste de dicts."""
    entries = []
    if not content:
        return entries

    for raw_line in content.splitlines():
        line = raw_line.strip()
        if not line or line.startswith('#'):
            continue

        parts = line.split()
        if len(parts) < 3:
            # ligne mal formée, on l'ignore plutôt que de planter le run (les options sont facultatives)
            continue

        entries.append({
            'src': parts[0],
            'path': parts[1],
            'fstype': parts[2],
            'opts': parts[3] if len(parts) > 3 else 'defaults',
            'dump': int(parts[4]) if len(parts) > 4 and parts[4].isdigit() else 0,
            'passno': int(parts[5]) if len(parts) > 5 and parts[5].isdigit() else 0,
        })

    return entries


def mounts_facts_to_entries(ansible_mounts):
    """Convertit ansible_mounts (facts) en entrées fstab, en excluant les
    montages non pertinents pour un fstab réel (bind-mounts de runtime
    conteneur avec UUID/device invalides, ex: N/A)."""

    # fstypes qui n'ont jamais de device/UUID réel et sont légitimes en fstab
    PSEUDO_FSTYPES = {
        'proc', 'sysfs', 'tmpfs', 'devtmpfs', 'devpts',
        'cgroup', 'cgroup2', 'mqueue', 'securityfs',
        'debugfs', 'tracefs', 'configfs', 'fusectl',
    }

    # Valeurs connues pour signaler l'absence d'UUID/device exploitable
    INVALID_VALUES = {'N/A', '-', '', None}

    entries = []
    for m in ansible_mounts or []:
        mount_path = m.get('mount', '')
        fstype = m.get('fstype', '')
        uuid = m.get('uuid')
        device = m.get('device', '')

        if fstype in PSEUDO_FSTYPES:
            # pas de source réelle attendue, on garde le device tel quel
            # (souvent déjà égal au fstype, ex: 'tmpfs', 'proc')
            src = device or fstype
        else:
            has_valid_uuid = uuid not in INVALID_VALUES
            has_valid_device = bool(device) and device not in INVALID_VALUES

            if has_valid_uuid:
                src = f"UUID={uuid}"
            elif has_valid_device:
                src = device
            else:
                # ni UUID ni device exploitable : probablement un bind-mount
                # de runtime conteneur (docker/lxc), à ignorer.
                continue

        entries.append({
            'src': src,
            'path': mount_path,
            'fstype': fstype,
            'opts': m.get('options', 'defaults'),
            'dump': 0,
            'passno': 1 if mount_path == '/' else 0,
        })

    return entries


class FilterModule(object):
    """Point d'entrée Ansible pour l'enregistrement des filtres Jinja."""

    def filters(self):
        return {
            'parse_fstab': parse_fstab,
            'mounts_facts_to_entries': mounts_facts_to_entries,
        }
