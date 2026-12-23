# -*- coding: utf-8 -*-
"""Filtre Ansible : fusionne deux listes de dicts par une clé commune."""

from __future__ import annotations

# Points de montage partagés par plusieurs entrées (swap) : c'est src qui les distingue
SHARED = ('none', 'swap')


def combine_by_key(base_list, override_list, key='path'):
    """Applique override_list sur base_list. Aucune entrée de base n'est perdue, même si la clé est en double."""
    result = [dict(item) for item in base_list or [] if item.get(key) is not None]

    for override in override_list or []:
        k = override.get(key)
        if k is None:
            continue

        matches = [entry for entry in result if entry[key] == k]
        if override.get('src') and (k in SHARED or len(matches) > 1):
            matches = [entry for entry in matches if entry.get('src') == override['src']]

        if override.get('state') == 'absent':
            result = [entry for entry in result if not any(entry is m for m in matches)]
            continue

        values = {kk: vv for kk, vv in override.items() if vv is not None and kk != 'state'}
        for entry in matches:
            entry.update(values)
        if not matches:
            result.append(values)

    return result


class FilterModule(object):
    def filters(self):
        return {'combine_by_key': combine_by_key}
