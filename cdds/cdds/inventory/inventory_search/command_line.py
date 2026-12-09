# (C) British Crown Copyright 2020-2026, Met Office.
# Please see LICENSE.md for license details.

import argparse
import os

from cdds.common.constants import INVENTORY_DB_FILENAME, INVENTORY_ROOT_DIR
from cdds.inventory.inventory_search.search import perform_user_query


MASS_PRODUCTION_LOCATION = 'moose:/adhoc/projects/cdds/production/'

# Search patterns use dataset IDs without inventory status/timestamp facets.
SEARCH_FACET_LIST = [
    'mip_era',
    'mip',
    'institution',
    'model',
    'experiment',
    'variant',
    'region',
    'frequency',
    'variable',
    'suffix',
    'grid'
]


def main_user_search():
    """Contains the main function calls for performing a search of the inventory.db
    using a users search terms and then printing the output.
    """
    arguments = parse_args()

    search_pattern = check_user_input(arguments.facet_pattern)

    facets_dict = populate_facets_dict(search_pattern)

    perform_user_query(facets_dict, arguments)


def parse_args():
    """Function for parsing any command line arguments or flags fiven

    Returns
    -------
    args : argparse.Namespace
        Contains the user arguments and default arguments
    """
    default_inventory_path = os.path.join(INVENTORY_ROOT_DIR, '{}.db'.format(INVENTORY_DB_FILENAME))

    epilog = (
        'Example usage:\n\n'
        '  Everything for one model and experiment:\n'
        '    `search_inventory MIP-DRS7.CMIP7.*.*.UKCM2-0-LL.1pctCO2.*.*.*.*.*.*`\n\n'
        '  Search with locations in MASS:\n'
        '    `search_inventory MIP-DRS7.CMIP7.CMIP.UKNCSP.UKCM2-0-LL.1pctCO2.r1i1p1f1.glb.mon.tas.tavg-h2m-hxy-u.* -s`'
    )
    parser = argparse.ArgumentParser('A command line tool for querying the inventory_cmip7.db database.',
                                     formatter_class=argparse.RawDescriptionHelpFormatter, epilog=epilog)
    parser.add_argument('facet_pattern',
                        help='Facet pattern to search for in the format '
                        '<drs_root>.<mip_era>.<mip>.<institution>.<model>.<experiment>.<variant>.<region>.<frequency>.'
                        '<variable>.<suffix>.<grid>. Any facet may be replaced by a * to act as a wildcard.')
    parser.add_argument('-s', '--show_location',
                        help='Flag to show individual file locations in MASS',
                        action='store_true')
    parser.add_argument('-d', '--directories_only',
                        help='Show directories but hide individual files',
                        action='store_true')
    parser.add_argument('-i', '--inventory_path',
                        help='Specify a path to a different inventory database file',
                        default=default_inventory_path,
                        metavar='')
    parser.add_argument('-l', '--mass_location',
                        help='Specify where the inventory should look in MASS. ',
                        default=MASS_PRODUCTION_LOCATION,
                        metavar='')
    args = parser.parse_args()

    return args


def check_user_input(input_string):
    """Checks that the correct number of facets have been passed in by the user
    and that there are no empty fields. Should raise a RuntimeError if fields
    are missing or the wrong number of fields are given.

    Parameters
    ----------
    input_string : string
        The users input search string.
    Returns
    -------
    input_list: list
        The user input string split on the "." character.
    """

    input_list = input_string.split('.')

    if len(input_list) != (len(SEARCH_FACET_LIST) + 1):
        raise RuntimeError('Incorrect number of arguments. '
                           + '{} given {} required.'.format(len(input_list), len(SEARCH_FACET_LIST)))

    if input_list[0] == 'MIP-DRS7':
        # Remove the drs root from inputs and search facets, this does not exist in the inventory database
        input_list = input_list[1:]
    else:
        raise RuntimeError('Expected MIP-DRS7 as first search facet, got ' + input_list[0])

    if '' in input_list:
        empty_arguments = [str(i + 1)
                           for i in range(len(input_list))
                           if input_list[i] == '']
        raise RuntimeError('Empty argument given in position(s) '
                           + '{}'.format(' '.join(empty_arguments)))

    return input_list


def populate_facets_dict(values):
    """Takes in the specific facets the user would like to match and returns a
    facets dictionary that will be used as an argument to build an SQL query.

    Parameters
    ----------
    values : list
        A list of the facets to search for
    Returns
    -------
    dict
        Key value pair dictionary of the facet type and the facet search term
    """

    facets = {k: v for k, v in zip(SEARCH_FACET_LIST, values) if v != '*'}

    return facets
