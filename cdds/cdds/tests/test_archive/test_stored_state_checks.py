# (C) British Crown Copyright 2019-2025, Met Office.
# Please see LICENSE.md for license details.
# pylint: disable = missing-docstring
"""Tests for :mod:`mass.py`."""
import os
import unittest

from metomi.isodatetime.data import TimePoint, Calendar, Duration
from metomi.isodatetime.parsers import TimePointParser

from cdds.common.plugins.plugins import PluginStore
from cdds.common.plugins.plugin_loader import load_plugin
from cdds.archive.constants import DATA_PUBLICATION_STATUS_DICT
from cdds.archive import stored_state_checks


class TestStoredStateChecks(unittest.TestCase):

    def setUp(self):
        Calendar.default().set_mode('360_day')
        load_plugin()

    def tearDown(self):
        PluginStore.clean_instance()

    def test_check_state_already_published_match_full(self):
        fname_list = [
            'pr_Amon_UKESM1-0-LL_ssp126_r1i1p1f2_gn_205001-205912.nc'
            'pr_Amon_UKESM1-0-LL_ssp126_r1i1p1f2_gn_206001-206912.nc'
            'pr_Amon_UKESM1-0-LL_ssp126_r1i1p1f2_gn_207001-207912.nc'
        ]
        dummy_mass_path = 'moose://dummy/path/to/archived/file'
        old_ts = 'v20190909'
        new_ts = 'v20191010'
        stored_state = 'AVAILABLE'
        test_var_dict = {
            'mip_table_id': 'Amon',
            'variable_id': 'tas',
            'frequency': 'mon',
            'new_datestamp': new_ts,
            'date_range': (TimePoint(year=2050, month_of_year=1, day_of_month=1),
                           TimePoint(year=2080, month_of_year=1, day_of_month=1)),
            'stored_data': {stored_state: {old_ts: [
                os.path.join(dummy_mass_path,
                             DATA_PUBLICATION_STATUS_DICT[stored_state],
                             old_ts,
                             fname1)
                for fname1 in fname_list
            ]}}
        }
        output_status = stored_state_checks.check_state_already_published(
            test_var_dict)
        ref_status = 'ALREADY_PUBLISHED'
        self.assertEqual(ref_status, output_status)

    def test_check_state_already_published_match_partial(self):
        fname_list = [
            'pr_Amon_UKESM1-0-LL_ssp126_r1i1p1f2_gn_205001-205912.nc',
            'pr_Amon_UKESM1-0-LL_ssp126_r1i1p1f2_gn_206001-206912.nc',
            'pr_Amon_UKESM1-0-LL_ssp126_r1i1p1f2_gn_207001-207912.nc',
        ]
        dummy_mass_path = 'moose://dummy/path/to/archived/file'
        old_ts = 'v20190909'
        new_ts = 'v20191010'
        stored_state = 'AVAILABLE'
        test_var_dict = {
            'mip_table_id': 'Amon',
            'variable_id': 'tas',
            'frequency': 'mon',
            'new_datestamp': new_ts,
            'date_range': (TimePoint(year=2050, month_of_year=1, day_of_month=1),
                           TimePoint(year=2080, month_of_year=1, day_of_month=1)),
            'stored_data': {stored_state: {old_ts: [
                os.path.join(dummy_mass_path,
                             DATA_PUBLICATION_STATUS_DICT[stored_state],
                             old_ts, fname1)
                for fname1 in fname_list[:-1]
            ]}}
        }
        output_status = stored_state_checks.check_state_already_published(
            test_var_dict)
        ref_status = 'ALREADY_PUBLISHED'
        self.assertEqual(ref_status, output_status)

    def test_check_state_already_published_nomatch(self):
        new_ts = 'v20191010'
        test_var_dict = {
            'mip_table_id': 'Amon',
            'variable_id': 'tas',
            'frequency': 'mon',
            'new_datestamp': new_ts,
            'date_range': (TimePoint(year=2050, month_of_year=1, day_of_month=1),
                           TimePoint(year=2080, month_of_year=1, day_of_month=1)),
            'stored_data': {}
        }
        output_status = stored_state_checks.check_state_already_published(
            test_var_dict)
        self.assertEqual(None, output_status)

    def test_check_state_appending_to_published_match(self):
        fname_list = [
            'pr_Amon_UKESM1-0-LL_ssp126_r1i1p1f2_gn_205001-205912.nc',
            'pr_Amon_UKESM1-0-LL_ssp126_r1i1p1f2_gn_206001-206912.nc',
            'pr_Amon_UKESM1-0-LL_ssp126_r1i1p1f2_gn_207001-207912.nc',
            'pr_Amon_UKESM1-0-LL_ssp126_r1i1p1f2_gn_208001-208912.nc',
        ]
        dummy_mass_path = 'moose://dummy/path/to/archived/file'
        dummy_data_path = '/path/to/mip/output/data'
        old_ts = 'v20190909'
        new_ts = 'v20191010'
        stored_state = 'AVAILABLE'
        test_var_dict = {
            'mip_table_id': 'Amon',
            'variable_id': 'tas',
            'frequency': 'mon',
            'new_datestamp': new_ts,
            'mip_output_files': [os.path.join(dummy_data_path, f1)
                                 for f1 in fname_list[2:]],
            'date_range': (TimePoint(year=2070, month_of_year=1, day_of_month=1),
                           TimePoint(year=2090, month_of_year=1, day_of_month=1)),
            'stored_data': {stored_state: {old_ts: [
                os.path.join(dummy_mass_path,
                             DATA_PUBLICATION_STATUS_DICT[stored_state],
                             old_ts, fname1)
                for fname1 in fname_list[:2]
            ]}}
        }
        output_status = stored_state_checks.check_state_extending_published(
            test_var_dict)
        ref_status = 'APPENDING'
        self.assertEqual(ref_status, output_status)

    def test_check_state_appending_to_embargoed_match(self):
        fname_list = [
            'pr_Amon_UKESM1-0-LL_ssp126_r1i1p1f2_gn_205001-205912.nc',
            'pr_Amon_UKESM1-0-LL_ssp126_r1i1p1f2_gn_206001-206912.nc',
            'pr_Amon_UKESM1-0-LL_ssp126_r1i1p1f2_gn_207001-207912.nc',
            'pr_Amon_UKESM1-0-LL_ssp126_r1i1p1f2_gn_208001-208912.nc',
        ]
        dummy_mass_path = 'moose://dummy/path/to/archived/file'
        dummy_data_path = '/path/to/mip/output/data'
        old_ts = 'v20190909'
        new_ts = 'v20191010'
        stored_state = 'EMBARGOED'
        test_var_dict = {
            'mip_table_id': 'Amon',
            'variable_id': 'tas',
            'frequency': 'mon',
            'new_datestamp': new_ts,
            'mip_output_files': [os.path.join(dummy_data_path, f1)
                                 for f1 in fname_list[2:]],
            'date_range': (TimePoint(year=2070, month_of_year=1, day_of_month=1),
                           TimePoint(year=2090, month_of_year=1, day_of_month=1)),
            'stored_data': {stored_state: {old_ts: [
                os.path.join(dummy_mass_path,
                             DATA_PUBLICATION_STATUS_DICT[stored_state],
                             old_ts, fname1)
                for fname1 in fname_list[:2]
            ]}}
        }
        output_status = stored_state_checks.check_state_extending_embargoed(
            test_var_dict)
        ref_status = 'APPENDING'
        self.assertEqual(ref_status, output_status)

    def test_check_state_appending_to_embargoed_match_gap(self):
        fname_list = [
            'ps_6hrLev_UKESM1-0-LL_ssp126_r1i1p1f2_gn_204001010600-205001010000.nc',
            'ps_6hrLev_UKESM1-0-LL_ssp126_r1i1p1f2_gn_205001010600-206001010000.nc',
        ]
        dummy_mass_path = 'moose://dummy/path/to/archived/file'
        dummy_data_path = '/path/to/mip/output/data'
        old_ts = 'v20190909'
        new_ts = 'v20191010'
        stored_state = 'EMBARGOED'
        test_var_dict = {
            'mip_table_id': '6hrLev',
            'variable_id': 'ps',
            'frequency': '6hrPt',
            'new_datestamp': new_ts,
            'mip_output_files': [os.path.join(dummy_data_path, f1)
                                 for f1 in fname_list[2:]],
            'date_range': (TimePoint(year=2060, month_of_year=1, day_of_month=1, hour_of_day=6),
                           TimePoint(year=2070, month_of_year=1, day_of_month=1)),
            'stored_data': {stored_state: {old_ts: [
                os.path.join(dummy_mass_path,
                             DATA_PUBLICATION_STATUS_DICT[stored_state],
                             old_ts, fname1)
                for fname1 in fname_list[:2]
            ]}}
        }
        output_status = stored_state_checks.check_state_extending_embargoed(
            test_var_dict)
        ref_status = 'APPENDING'
        self.assertEqual(ref_status, output_status)

        test_var_dict['date_range'] = (
            TimePoint(year=2030, month_of_year=1, day_of_month=1, hour_of_day=6),
            TimePoint(year=2040, month_of_year=1, day_of_month=1))
        output_status = stored_state_checks.check_state_extending_embargoed(
            test_var_dict)
        ref_status = 'PREPENDING'
        self.assertEqual(ref_status, output_status)

    def test_check_state_appending_to_embargoed_match_gap_cmip7_tavg(self):
        load_plugin('CMIP7')
        files_in_mass = [
            'tas_tavg-h2m-hxy-u_6hr_glb_g137_UKCM2a-0-HH_amip_r1i1p1f1_200001010300-200012302100.nc',
            'tas_tavg-h2m-hxy-u_6hr_glb_g137_UKCM2a-0-HH_amip_r1i1p1f1_200101010300-200112302100.nc',
        ]
        files_to_append = [
            'tas_tavg-h2m-hxy-u_6hr_glb_g137_UKCM2a-0-HH_amip_r1i1p1f1_200201010300-200212302100.nc',
            'tas_tavg-h2m-hxy-u_6hr_glb_g137_UKCM2a-0-HH_amip_r1i1p1f1_200301010300-200312302100.nc',
        ]
        dummy_mass_path = 'moose://dummy/path/to/archived/file'
        dummy_data_path = '/path/to/mip/output/data'
        old_ts = 'v20190909'
        new_ts = 'v20191010'
        stored_state = 'EMBARGOED'
        test_var_dict = {
            'mip_table_id': 'atmos',
            'variable_id': 'tas_tavg-h2m-hxy-u',
            'frequency': '6hr',
            'new_datestamp': new_ts,
            'mip_output_files': [os.path.join(dummy_data_path, f1)
                                 for f1 in files_to_append],
            'date_range': (TimePoint(year=2002, month_of_year=1, day_of_month=1, hour_of_day=0),
                           TimePoint(year=2004, month_of_year=1, day_of_month=1, hour_of_day=3)),
            'stored_data': {stored_state: {old_ts: [
                os.path.join(dummy_mass_path,
                             DATA_PUBLICATION_STATUS_DICT[stored_state],
                             old_ts, fname1)
                for fname1 in files_in_mass
            ]}}
        }
        output_status = stored_state_checks.check_state_extending_embargoed(
            test_var_dict)
        ref_status = 'APPENDING'
        self.assertEqual(ref_status, output_status)

    def test_check_state_appending_to_embargoed_match_gap_cmip7_tpt(self):

        load_plugin('CMIP7')

        files_in_mass = [
            'tas_tpt-h2m-hxy-u_6hr_glb_g137_UKCM2a-0-HH_amip_r1i1p1f1_200001010600-200101010000.nc',
            'tas_tpt-h2m-hxy-u_6hr_glb_g137_UKCM2a-0-HH_amip_r1i1p1f1_200101010600-200201010000.nc',
        ]
        files_to_append = [
            'tas_tpt-h2m-hxy-u_6hr_glb_g137_UKCM2a-0-HH_amip_r1i1p1f1_200201010600-200301010000.nc',
            'tas_tpt-h2m-hxy-u_6hr_glb_g137_UKCM2a-0-HH_amip_r1i1p1f1_200301010600-200401010000.nc',
        ]
        dummy_mass_path = 'moose://dummy/path/to/archived/file'
        dummy_data_path = '/path/to/mip/output/data'
        old_ts = 'v20190909'
        new_ts = 'v20191010'
        stored_state = 'EMBARGOED'
        test_var_dict = {
            'mip_table_id': 'atmos',
            'variable_id': 'tas_tpt-h2m-hxy-u',
            'frequency': '6hr',
            'new_datestamp': new_ts,
            'mip_output_files': [os.path.join(dummy_data_path, f1)
                                 for f1 in files_to_append],
            'date_range': (TimePoint(year=2002, month_of_year=1, day_of_month=1, hour_of_day=0),
                           TimePoint(year=2004, month_of_year=1, day_of_month=1, hour_of_day=6)),
            'stored_data': {stored_state: {old_ts: [
                os.path.join(dummy_mass_path,
                             DATA_PUBLICATION_STATUS_DICT[stored_state],
                             old_ts, fname1)
                for fname1 in files_in_mass
            ]}}
        }
        output_status = stored_state_checks.check_state_extending_embargoed(
            test_var_dict)
        ref_status = 'APPENDING'
        self.assertEqual(ref_status, output_status)

    def test_check_state_prepending_to_embargoed_match_gap_cmip7_tavg(self):
        load_plugin('CMIP7')
        files_to_prepend = [
            'tas_tavg-h2m-hxy-u_6hr_glb_g137_UKCM2a-0-HH_amip_r1i1p1f1_200001010300-200012302100.nc',
            'tas_tavg-h2m-hxy-u_6hr_glb_g137_UKCM2a-0-HH_amip_r1i1p1f1_200101010300-200112302100.nc',
        ]
        files_in_mass = [
            'tas_tavg-h2m-hxy-u_6hr_glb_g137_UKCM2a-0-HH_amip_r1i1p1f1_200201010300-200212302100.nc',
            'tas_tavg-h2m-hxy-u_6hr_glb_g137_UKCM2a-0-HH_amip_r1i1p1f1_200301010300-200312302100.nc',
        ]
        dummy_mass_path = 'moose://dummy/path/to/archived/file'
        dummy_data_path = '/path/to/mip/output/data'
        old_ts = 'v20190909'
        new_ts = 'v20191010'
        stored_state = 'EMBARGOED'
        test_var_dict = {
            'mip_table_id': 'atmos',
            'variable_id': 'tas_tavg-h2m-hxy-u',
            'frequency': '6hr',
            'new_datestamp': new_ts,
            'mip_output_files': [os.path.join(dummy_data_path, f1)
                                    for f1 in files_to_prepend],
            'date_range': (TimePoint(year=2000, month_of_year=1, day_of_month=1, hour_of_day=0),
                            TimePoint(year=2002, month_of_year=1, day_of_month=1, hour_of_day=3)),
            'stored_data': {stored_state: {old_ts: [
                os.path.join(dummy_mass_path,
                                DATA_PUBLICATION_STATUS_DICT[stored_state],
                                old_ts, fname1)
                for fname1 in files_in_mass
            ]}}
        }
        output_status = stored_state_checks.check_state_extending_embargoed(
            test_var_dict)
        ref_status = 'PREPENDING'
        self.assertEqual(ref_status, output_status)

    def test_check_state_prepending_to_embargoed_match_gap_cmip7_tpt(self):
        load_plugin('CMIP7')
        files_to_prepend = [
            'tas_tpt-h2m-hxy-u_6hr_glb_g137_UKCM2a-0-HH_amip_r1i1p1f1_200001010600-200101010000.nc',
            'tas_tpt-h2m-hxy-u_6hr_glb_g137_UKCM2a-0-HH_amip_r1i1p1f1_200101010600-200201010000.nc',
        ]
        files_in_mass = [
            'tas_tpt-h2m-hxy-u_6hr_glb_g137_UKCM2a-0-HH_amip_r1i1p1f1_200201010600-200301010000.nc',
            'tas_tpt-h2m-hxy-u_6hr_glb_g137_UKCM2a-0-HH_amip_r1i1p1f1_200301010600-200401010000.nc',
        ]
        dummy_mass_path = 'moose://dummy/path/to/archived/file'
        dummy_data_path = '/path/to/mip/output/data'
        old_ts = 'v20190909'
        new_ts = 'v20191010'
        stored_state = 'EMBARGOED'
        test_var_dict = {
            'mip_table_id': 'atmos',
            'variable_id': 'tas_tpt-h2m-hxy-u',
            'frequency': '6hr',
            'new_datestamp': new_ts,
            'mip_output_files': [os.path.join(dummy_data_path, f1)
                                    for f1 in files_to_prepend],
            'date_range': (TimePoint(year=2000, month_of_year=1, day_of_month=1, hour_of_day=0),
                            TimePoint(year=2002, month_of_year=1, day_of_month=1, hour_of_day=6)),
            'stored_data': {stored_state: {old_ts: [
                os.path.join(dummy_mass_path,
                                DATA_PUBLICATION_STATUS_DICT[stored_state],
                                old_ts, fname1)
                for fname1 in files_in_mass
            ]}}
        }
        output_status = stored_state_checks.check_state_extending_embargoed(
            test_var_dict)
        ref_status = 'PREPENDING'
        self.assertEqual(ref_status, output_status)

    def test_check_state_appending_to_published_nomatch(self):
        fname_list = [
            'pr_Amon_UKESM1-0-LL_ssp126_r1i1p1f2_gn_205001-205912.nc',
            'pr_Amon_UKESM1-0-LL_ssp126_r1i1p1f2_gn_206001-206912.nc',
            'pr_Amon_UKESM1-0-LL_ssp126_r1i1p1f2_gn_207001-207912.nc',
        ]
        dummy_mass_path = 'moose://dummy/path/to/archived/file'
        old_ts = 'v20190909'
        new_ts = 'v20191010'
        stored_state = 'AVAILABLE'
        test_var_dict = {
            'mip_table_id': 'Amon',
            'variable_id': 'tas',
            'frequency': 'mon',
            'new_datestamp': new_ts,
            'date_range': (TimePoint(year=2050, month_of_year=1, day_of_month=1),
                           TimePoint(year=2080, month_of_year=1, day_of_month=1)),
            'stored_data': {stored_state: {old_ts: [
                os.path.join(dummy_mass_path,
                             DATA_PUBLICATION_STATUS_DICT[stored_state],
                             old_ts, fname1)
                for fname1 in fname_list[:-1]
            ]}}
        }

        output_status = stored_state_checks.check_state_extending_published(
            test_var_dict)
        self.assertEqual(None, output_status)

    def test_check_state_appending_to_embargoed_nomatch(self):
        fname_list = [
            'pr_Amon_UKESM1-0-LL_ssp126_r1i1p1f2_gn_205001-205912.nc',
            'pr_Amon_UKESM1-0-LL_ssp126_r1i1p1f2_gn_206001-206912.nc',
            'pr_Amon_UKESM1-0-LL_ssp126_r1i1p1f2_gn_207001-207912.nc',
        ]
        dummy_mass_path = 'moose://dummy/path/to/archived/file'
        old_ts = 'v20190909'
        new_ts = 'v20191010'
        stored_state = 'EMBARGOED'
        test_var_dict = {
            'mip_table_id': 'Amon',
            'variable_id': 'tas',
            'frequency': 'mon',
            'new_datestamp': new_ts,
            'date_range': (TimePoint(year=2050, month_of_year=1, day_of_month=1),
                           TimePoint(year=2080, month_of_year=1, day_of_month=1)),
            'stored_data': {stored_state: {old_ts: [
                os.path.join(dummy_mass_path,
                             DATA_PUBLICATION_STATUS_DICT[stored_state],
                             old_ts, fname1)
                for fname1 in fname_list[:-1]
            ]}}
        }

        output_status = stored_state_checks.check_state_extending_embargoed(
            test_var_dict)
        self.assertEqual(None, output_status)

    def test_check_state_prepending_to_published_match(self):
        file_names = [
            'pr_Amon_UKESM1-0-LL_ssp126_r1i1p1f2_gn_205001-205912.nc',
            'pr_Amon_UKESM1-0-LL_ssp126_r1i1p1f2_gn_206001-206912.nc',
            'pr_Amon_UKESM1-0-LL_ssp126_r1i1p1f2_gn_207001-207912.nc',
            'pr_Amon_UKESM1-0-LL_ssp126_r1i1p1f2_gn_208001-208912.nc',
        ]
        mass_path = 'moose://dummy/path/to/archived/file'
        data_path = '/path/to/mip/output/data'
        old_datestamp = 'v20190909'
        new_datestamp = 'v20191010'
        stored_state = 'AVAILABLE'
        file_datestamps = [
            os.path.join(mass_path, DATA_PUBLICATION_STATUS_DICT[stored_state], old_datestamp, file_name)
            for file_name in file_names[:2]
        ]
        var_dict = {
            'mip_table_id': 'Amon',
            'variable_id': 'tas',
            'frequency': 'mon',
            'new_datestamp': new_datestamp,
            'mip_output_files': [os.path.join(data_path, file_name) for file_name in file_names[2:]],
            'date_range': (TimePoint(year=2040, month_of_year=1, day_of_month=1),
                           TimePoint(year=2050, month_of_year=1, day_of_month=1)),
            'stored_data': {
                stored_state:
                    {
                        old_datestamp: file_datestamps
                    }
            }
        }

        status = stored_state_checks.check_state_extending_published(var_dict)
        self.assertEqual('PREPENDING', status)

    def test_check_state_prepending_to_embargoed_match(self):
        file_names = [
            'pr_Amon_UKESM1-0-LL_ssp126_r1i1p1f2_gn_205001-205912.nc',
            'pr_Amon_UKESM1-0-LL_ssp126_r1i1p1f2_gn_206001-206912.nc',
            'pr_Amon_UKESM1-0-LL_ssp126_r1i1p1f2_gn_207001-207912.nc',
            'pr_Amon_UKESM1-0-LL_ssp126_r1i1p1f2_gn_208001-208912.nc',
        ]
        mass_path = 'moose://dummy/path/to/archived/file'
        data_path = '/path/to/mip/output/data'
        old_datestamp = 'v20190909'
        new_datestamp = 'v20191010'
        stored_state = 'EMBARGOED'
        file_datestamps = [
            os.path.join(mass_path, DATA_PUBLICATION_STATUS_DICT[stored_state], old_datestamp, file_name)
            for file_name in file_names[:2]
        ]
        var_dict = {
            'mip_table_id': 'Amon',
            'variable_id': 'tas',
            'frequency': 'mon',
            'new_datestamp': new_datestamp,
            'mip_output_files': [os.path.join(data_path, file_name) for file_name in file_names[2:]],
            'date_range': (TimePoint(year=2040, month_of_year=1, day_of_month=1),
                           TimePoint(year=2050, month_of_year=1, day_of_month=1)),
            'stored_data': {
                stored_state:
                    {
                        old_datestamp: file_datestamps
                    }
            }
        }

        status = stored_state_checks.check_state_extending_embargoed(var_dict)
        self.assertEqual('PREPENDING', status)

    def test_check_state_prepending_to_published_no_match(self):
        file_names = [
            'pr_Amon_UKESM1-0-LL_ssp126_r1i1p1f2_gn_205001-205912.nc',
            'pr_Amon_UKESM1-0-LL_ssp126_r1i1p1f2_gn_206001-206912.nc',
            'pr_Amon_UKESM1-0-LL_ssp126_r1i1p1f2_gn_207001-207912.nc',
        ]
        mass_path = 'moose://dummy/path/to/archived/file'
        old_datestamp = 'v20190909'
        new_datestamp = 'v20191010'
        stored_state = 'AVAILABLE'
        files_datestamps = [
            os.path.join(mass_path, DATA_PUBLICATION_STATUS_DICT[stored_state], old_datestamp, file_name)
            for file_name in file_names[:-1]
        ]
        var_dict = {
            'mip_table_id': 'Amon',
            'variable_id': 'tas',
            'frequency': 'mon',
            'new_datestamp': new_datestamp,
            'date_range': (TimePoint(year=2050, month_of_year=1, day_of_month=1),
                           TimePoint(year=2080, month_of_year=1, day_of_month=1)),
            'stored_data': {
                stored_state: {
                    old_datestamp: files_datestamps
                }
            }
        }

        status = stored_state_checks.check_state_extending_published(var_dict)
        self.assertEqual(None, status)

    def test_check_state_prepending_to_embargoed_no_match(self):
        file_names = [
            'pr_Amon_UKESM1-0-LL_ssp126_r1i1p1f2_gn_205001-205912.nc',
            'pr_Amon_UKESM1-0-LL_ssp126_r1i1p1f2_gn_206001-206912.nc',
            'pr_Amon_UKESM1-0-LL_ssp126_r1i1p1f2_gn_207001-207912.nc',
        ]
        mass_path = 'moose://dummy/path/to/archived/file'
        old_datestamp = 'v20190909'
        new_datestamp = 'v20191010'
        stored_state = 'EMBARGOED'
        files_datestamps = [
            os.path.join(mass_path, DATA_PUBLICATION_STATUS_DICT[stored_state], old_datestamp, file_name)
            for file_name in file_names[:-1]
        ]
        var_dict = {
            'mip_table_id': 'Amon',
            'variable_id': 'tas',
            'frequency': 'mon',
            'new_datestamp': new_datestamp,
            'date_range': (TimePoint(year=2050, month_of_year=1, day_of_month=1),
                           TimePoint(year=2080, month_of_year=1, day_of_month=1)),
            'stored_data': {
                stored_state: {
                    old_datestamp: files_datestamps
                }
            }
        }

        status = stored_state_checks.check_state_extending_embargoed(var_dict)
        self.assertEqual(None, status)

    def test_check_state_recovery_continuation_match(self):
        fname_list = [
            'pr_Amon_UKESM1-0-LL_ssp126_r1i1p1f2_gn_205001-205912.nc',
            'pr_Amon_UKESM1-0-LL_ssp126_r1i1p1f2_gn_206001-206912.nc',
            'pr_Amon_UKESM1-0-LL_ssp126_r1i1p1f2_gn_207001-207912.nc',
            'pr_Amon_UKESM1-0-LL_ssp126_r1i1p1f2_gn_208001-208912.nc',
        ]
        dummy_mass_path = 'moose://dummy/path/to/archived/file'
        dummy_data_path = '/path/to/mip/output/data'
        old_ts = 'v20190909'
        new_ts = 'v20191010'
        stored_state = 'EMBARGOED'
        test_var_dict = {
            'mip_table_id': 'Amon',
            'variable_id': 'tas',
            'frequency': 'mon',
            'new_datestamp': new_ts,
            'mip_output_files': [os.path.join(dummy_data_path, f1)
                                 for f1 in fname_list],
            'date_range': (TimePoint(year=2050, month_of_year=1, day_of_month=1),
                           TimePoint(year=2090, month_of_year=1, day_of_month=1)),
            'stored_data': {
                'EMBARGOED': {
                    old_ts: [os.path.join(dummy_mass_path,
                                          DATA_PUBLICATION_STATUS_DICT[
                                              stored_state], old_ts,
                                          fname1) for fname1 in
                             fname_list[:2]]},
                'WITHDRAWN': {}
            },

        }
        out_status = stored_state_checks.check_state_recovery_continuation(
            test_var_dict)
        ref_status = 'PROCESSING_CONTINUATION'
        self.assertEqual(ref_status, out_status)

    def test_check_state_recovery_continuation_nomatch(self):
        fname_list = [
            'pr_Amon_UKESM1-0-LL_ssp126_r1i1p1f2_gn_205001-205912.nc',
            'pr_Amon_UKESM1-0-LL_ssp126_r1i1p1f2_gn_206001-206912.nc',
            'pr_Amon_UKESM1-0-LL_ssp126_r1i1p1f2_gn_207001-207912.nc',
            'pr_Amon_UKESM1-0-LL_ssp126_r1i1p1f2_gn_208001-208912.nc',
        ]
        dummy_mass_path = 'moose://dummy/path/to/archived/file'
        dummy_data_path = '/path/to/mip/output/data'
        old_ts = 'v20190909'
        new_ts = 'v20191010'
        stored_state = 'AVAILABLE'
        test_var_dict = {
            'mip_table_id': 'Amon',
            'variable_id': 'tas',
            'frequency': 'mon',
            'new_datestamp': new_ts,
            'mip_output_files': [os.path.join(dummy_data_path, f1)
                                 for f1 in fname_list],
            'date_range': (TimePoint(year=2050, month_of_year=1, day_of_month=1),
                           TimePoint(year=2090, month_of_year=1, day_of_month=1)),
            'stored_data': {
                'AVAILABLE': {
                    old_ts: [os.path.join(dummy_mass_path,
                                          DATA_PUBLICATION_STATUS_DICT[
                                              stored_state], old_ts,
                                          fname1) for fname1 in
                             fname_list[:2]]},
                'EMBARGOED': {},
            }
        }
        out_status = stored_state_checks.check_state_recovery_continuation(
            test_var_dict)
        self.assertEqual(None, out_status)

    def test_check_state_withdrawn_match(self):
        fname1 = 'pr_Amon_UKESM1-0-LL_ssp126_r1i1p1f2_gn_205001-210012.nc'
        dummy_mass_path = 'moose://dummy/path/to/archived/file'
        old_ts = 'v20190909'
        new_ts = 'v20191010'
        test_var_dict = {
            'mip_table_id': 'Amon',
            'variable_id': 'tas',
            'frequency': 'mon',
            'new_datestamp': new_ts,
            'stored_data': {'WITHDRAWN': {old_ts: [
                os.path.join(dummy_mass_path, 'withdrawn', old_ts,
                             fname1)]}}
        }
        output_status = stored_state_checks.check_state_withdrawn(
            test_var_dict)
        ref_status = 'PREVIOUSLY_WITHDRAWN'
        self.assertEqual(ref_status, output_status)

    def test_check_state_withdrawn_nomatch(self):
        new_ts = 'v20191010'
        test_var_dict = {
            'mip_table_id': 'Amon',
            'variable_id': 'tas',
            'new_datestamp': new_ts,
            'stored_data': {'EMBARGOED': {}, 'WITHDRAWN': {}},
        }
        output_status = stored_state_checks.check_state_withdrawn(
            test_var_dict)
        self.assertEqual(None, output_status)

    def test_check_state_previously_published_datestamp_match(self):
        dummy_mass_path = 'moose://dummy/path/to/archived/file'
        fname1 = 'pr_Amon_UKESM1-0-LL_ssp126_r1i1p1f2_gn_205001-210012.nc'
        new_ts = 'v20190303'
        test_var_dict = {
            'mip_table_id': 'Amon',
            'variable_id': 'tas',
            'frequency': 'mon',
            'new_datestamp': new_ts,
            'stored_data': {'AVAILABLE': {new_ts: [
                os.path.join(dummy_mass_path, 'embargoed', new_ts,
                             fname1)]}}
        }
        output_state = (
            stored_state_checks.check_state_previously_published_datestamp(
                test_var_dict))
        ref_state = 'DATESTAMP_REUSE'
        self.assertEqual(ref_state, output_state)

    def test_check_state_previously_published_datestamp_nomatch(self):
        dummy_mass_path = 'moose://dummy/path/to/archived/file'
        fname1 = 'pr_Amon_UKESM1-0-LL_ssp126_r1i1p1f2_gn_205001-210012.nc'
        old_ts = 'v20190909'
        new_ts = 'v20191010'
        test_var_dict = {
            'mip_table_id': 'Amon',
            'variable_id': 'tas',
            'frequency': 'mon',
            'new_datestamp': new_ts,
            'stored_data': {'WITHDRAWN': {old_ts: [
                os.path.join(dummy_mass_path, 'withdrawn', old_ts,
                             fname1)]}}
        }
        output_state = (
            stored_state_checks.check_state_previously_published_datestamp(
                test_var_dict))
        self.assertEqual(None, output_state)

    def test_check_state_first_publication_match(self):
        test_var_dict = {'mip_table_id': 'Amon',
                         'variable_id': 'tas',
                         'stored_data': {'EMBARGOED': {}, 'WITHDRAWN': {}}}

        output_state = stored_state_checks.check_state_first_publication(
            test_var_dict)
        reference_state = 'FIRST_PUBLICATION'
        self.assertEqual(reference_state, output_state)

    def test_check_state_first_publication_no_match(self):
        dummy_mass_path = 'moose://dummy/path/to/archived/file'
        fname1 = 'pr_Amon_UKESM1-0-LL_ssp126_r1i1p1f2_gn_205001-210012.nc'
        test_var_dict = {
            'mip_table_id': 'Amon',
            'variable_id': 'tas',
            'frequency': 'mon',
            'stored_data': {'EMBARGOED': {'v20191112': [
                os.path.join(dummy_mass_path, 'embargoed/v20191112/',
                             fname1)]}}
        }
        output_state = stored_state_checks.check_state_first_publication(
            test_var_dict)
        self.assertEqual(None, output_state)

    def test_multiple_embargoed_match(self):
        dummy_mass_path = 'moose://dummy/path/to/archived/file'
        fname1 = 'pr_Amon_UKESM1-0-LL_ssp126_r1i1p1f2_gn_205001-210012.nc'
        test_var_dict = {
            'mip_table_id': 'Amon',
            'variable_id': 'tas',
            'frequency': 'mon',
            'new_datestamp': 'v20191103',
            'stored_data': {'EMBARGOED': {'v20191021': [
                os.path.join(dummy_mass_path, 'embargoed/v20191112/',
                             fname1)]}}
        }
        output_state = stored_state_checks.check_state_multiple_embargoed(
            test_var_dict)
        reference_state = 'MULTIPLE_EMBARGOED'
        self.assertEqual(reference_state, output_state)

    def test_multiple_embargoed_nomatch(self):
        dummy_mass_path = 'moose://dummy/path/to/archived/file'
        fname1 = 'pr_Amon_UKESM1-0-LL_ssp126_r1i1p1f2_gn_205001-210012.nc'
        test_var_dict = {
            'mip_table_id': 'Amon',
            'variable_id': 'tas',
            'frequency': 'mon',
            'new_datestamp': 'v20191103',
            'stored_data': {'WITHDRAWN': {'v20191021': [
                os.path.join(dummy_mass_path, 'withdrawn/v20191112/',
                             fname1)]}}
        }
        output_state = stored_state_checks.check_state_multiple_embargoed(
            test_var_dict)
        self.assertEqual(None, output_state)

    def test_calculate_extending_state_fixed_field(self):
        var_dict = {'date_range': (None, None)}
        result = stored_state_checks._calculate_extending_state(var_dict, {})
        self.assertEqual(None, result, "Failed to capture extending state for fixed fields as 'None'.")

    def test_calculate_extending_state_appending(self):
        load_plugin()
        var_dict = {
            "date_range": (TimePointParser().parse("1900-01-01T00:00:00Z"),
                           TimePointParser().parse("1910-01-01T00:00:00Z")),
            'frequency': 'mon',
            'variable_id': 'Amon.pr'
        }
        fname = ['moose://dummy/path/to/archived/file/pr_Amon_UKESM1-0-LL_ssp126_r1i1p1f2_gn_185001-189912.nc']
        result = stored_state_checks._calculate_extending_state(var_dict, {'202001': fname})

        self.assertEqual(result, 'APPENDING', "Failed to identify appending state.")

    def test_calculate_extending_state_prepending(self):
        load_plugin()
        var_dict = {
            "date_range": (TimePointParser().parse("1900-01-01T00:00:00Z"),
                            TimePointParser().parse("1910-01-01T00:00:00Z")),
            'frequency': 'mon',
            'variable_id': 'Amon.pr'
        }
        fname = ['moose://dummy/path/to/archived/file/pr_Amon_UKESM1-0-LL_ssp126_r1i1p1f2_gn_191001-192001.nc']
        result = stored_state_checks._calculate_extending_state(var_dict, {'202001': fname})

        self.assertEqual(result, 'PREPENDING', "Failed to identify prepending state.")

    def test_calculate_extending_state_none_cmip6(self):
        load_plugin()
        var_dict = {
            "date_range": (TimePointParser().parse("1900-01-01T00:00:00Z"),
                            TimePointParser().parse("1910-01-01T00:00:00Z")),
            'frequency': 'mon',
            'variable_id': 'Amon.pr'
        }
        fname = ['moose://dummy/path/to/archived/file/pr_Amon_UKESM1-0-LL_ssp126_r1i1p1f2_gn_200001-205001.nc']
        result = stored_state_checks._calculate_extending_state(var_dict, {'202001': fname})

        self.assertEqual(result, None, "Failed to return `None` when unable to determine extending state")

    def test_calc_freq_with_allowed_gaps_cmip7(self):
        load_plugin("CMIP7")  # Specify the CMIP7 plugin
        plugin = PluginStore.instance().get_plugin()
        var_dict = {'variable_id': 'zostoga_tpt-u-hm-sea'}
        cmip7_expected = {'6hr': Duration(hours=6), '3hr': Duration(hours=3), '1hr': Duration(hours=1)}
        allowed_gaps = stored_state_checks._calc_freq_with_allowed_gaps(plugin, var_dict)
        self.assertEqual(cmip7_expected, allowed_gaps, "Failed to identify allowed gaps for CMIP7 timepoint variables")

    def test_calc_freq_with_allowed_gaps_default_cmip6(self):
        load_plugin()  # Default plugin
        plugin = PluginStore.instance().get_plugin()
        var_dict = {'variable_id': 'tas'}
        expected = {'6hrPt': Duration(hours=6), '3hrPt': Duration(hours=3), '1hrPt': Duration(hours=1)}
        allowed_gaps = stored_state_checks._calc_freq_with_allowed_gaps(plugin, var_dict)
        self.assertEqual(expected, allowed_gaps, "Failed to identify default values for frequencies with allowed gaps "
                         "for timepoint variables in CMIP6")

    def test_calc_freq_with_allowed_gaps_default_cmip7(self):
        load_plugin("CMIP7")  # Specify CMIP7 plugin
        plugin = PluginStore.instance().get_plugin()
        var_dict = var_dict = {'variable_id': 'zostoga_tavg-u-hm-sea'}
        expected = {'6hr': Duration(hours=6), '3hr': Duration(hours=3), '1hr': Duration(hours=1)}
        allowed_gaps = stored_state_checks._calc_freq_with_allowed_gaps(plugin, var_dict)
        self.assertEqual(expected, allowed_gaps, "Failed to identify default values for frequencies with allowed gaps "
                            "for timepoint variables in CMIP7")


if __name__ == '__main__':
    unittest.main()
