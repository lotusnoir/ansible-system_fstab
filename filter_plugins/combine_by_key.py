# -*- coding: utf-8 -*-
"""Filtre Ansible : fusionne deux listes de dicts par une clé commune."""

from __future__ import annotations


def combine_by_key(base_list, override_list, key='path'):
    index = {}
    order = []

    for item in base_list or []:
        k = item.get(key)
        if k is None:
            continue
        index[k] = dict(item)
        order.append(k)

    for override in override_list or []:
        k = override.get(key)
        if k is None:
            continue

        if override.get('state') == 'absent':
            index.pop(k, None)
            if k in order:
                order.remove(k)
            continue

        if k in index:
            merged = dict(index[k])
            merged.update({kk: vv for kk, vv in override.items()
                           if vv is not None and kk != 'state'})
            index[k] = merged
        else:
            new_item = {kk: vv for kk, vv in override.items() if kk != 'state'}
            index[k] = new_item
            order.append(k)

    return [index[k] for k in order]


class FilterModule(object):
    def filters(self):
        return {'combine_by_key': combine_by_key}
