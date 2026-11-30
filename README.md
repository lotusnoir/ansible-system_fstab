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

Configure fstab

## Requirements

none

## Role variables

See [variables](/defaults/main.yml) for the full list with raw defaults.

## Examples

```yaml
---
- hosts: system_fstab
  become: true
  become_method: sudo
  gather_facts: true
  roles:
    - role: ansible-system_fstab # or lotusnoir.base.system_fstab
```

## License

This project is licensed under Apache License. See [LICENSE](/LICENSE) for more details.

## Author Information

- [Philippe LEAL](https://github.com/lotusnoir)
