#!/usr/bin/env python
"""
Create the module parameters cross-reference links for ZFS-Module_Parameters.md

CDDL HEADER START
The contents of this file are subject to the terms of the
Common Development and Distribution License (the "License").
You may not use this file except in compliance with the License.
 
You can obtain a copy of the license at zfs/LICENSE or online at
https://opensource.org/licenses/CDDL-1.0
See the License for the specific language governing permissions
and limitations under the License.

When distributing Covered Code, include this CDDL HEADER in each
file and include the License file at usr/src/OPENSOLARIS.LICENSE.
If applicable, add the following below this CDDL HEADER, with the
fields enclosed by brackets "[]" replaced with your own identifying
information: Portions Copyright [yyyy] [name of copyright owner]

CDDL HEADER END

Copyright 2018 Richard Elling

"""
from __future__ import print_function
import sys
import os
import re

from argparse import ArgumentParser


def get_args():
    """
    handle command line parameters

    :return: parsed command line options
    """

    parser = ArgumentParser(
        description='Create module parameters cross-reference links for '
                    'ZFS-Module_Parameters.md')
    parser.add_argument('--filename', '-f', action='store',
                        default='ZFS-Module_Parameters.md',
                        help='Module parameters markdown file')
    return parser.parse_args()


def trim_prefix(s):
    """
    remove prefix string from parameter for better sorting

    :param s: parameter string
    :type s: str
    :return: trimmed parameter string
    :rtype: str
    """
    if len(s) < 5:
        return s
    if re.match('^zfs_', s):
        return s[4:]
    return s


def get_tags(s):
    """
    get the tags from a Tags string. The tags are comma-separated, not space-
    separated.

    :param s: Tags line
    :type s: str
    :return: list of tags
    :rtype: list
    """
    t = s.split()
    if len(t) < 4 or t[0] != '|' or t[1] != 'Tags' or t[2] != '|':
        return []
    u = ' '.join(t[3:])
    res = []
    for i in [v.lstrip() for v in u.split(',')]:
        if re.match('\[.*\]', i):
            res.append(i[i.index('[') + 1:i.index(']')])
        else:
            res.append(i)
    return res


def main():
    """
    main program

    :return: exit code
    """
    options = get_args()
    if not os.path.isfile(options.filename):
        print('error: filename {} not found, is nfs-server running?'.format(
            options.filename))
        return 1

    tags = {}
    params = {}

    try:
        with open(options.filename) as f:
            current_param = ''
            for line in f:
                s = line.split()
                if len(s) < 2:
                    continue
                if s[0] == '###':
                    current_param = trim_prefix(s[1])
                    params.update({current_param: s[1]})
                if current_param and s[1] == 'Tags':
                    for tag in get_tags(line):
                        if tag in tags:
                            tags[tag].append(current_param)
                        else:
                            tags[tag] = [current_param]
    except OSError as exc:
        print(exc)
        return 1
    except Exception as exc:
        print('unexpected error: {}'.format(exc))
        return 2

    print('## Tags')
    for tag in sorted(tags.keys(), key=str.lower):
        print('#### {}'.format(tag))
        for s in sorted(tags[tag]):
            print('  * [{0:}](#{0:})'.format(params.get(s, 'error')))

    print('## Index')
    for param in sorted(params.keys(), key=str.lower):
        print('  * [{0:}](#{0:})'.format(params.get(param, 'error')))

    return 0


if __name__ == '__main__':
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        pass
