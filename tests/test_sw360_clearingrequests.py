# -------------------------------------------------------------------------------
# Copyright (c) 2021-2026 Siemens
# All Rights Reserved.
# Authors: thomas.graf@siemens.com
#
# Licensed under the MIT license.
# SPDX-License-Identifier: MIT
# -------------------------------------------------------------------------------

import sys
import unittest
import warnings

import responses

sys.path.insert(1, "..")

from sw360 import SW360  # noqa: E402


class Sw360TestClearingRequests(unittest.TestCase):
    MYTOKEN = "MYTOKEN"
    MYURL = "https://my.server.com/"
    ERROR_MSG_NO_LOGIN = "Unable to login"

    def setUp(self) -> None:
        warnings.filterwarnings(
            "ignore", category=ResourceWarning,
            message="unclosed.*<ssl.SSLSocket.*>")

    def _add_login_response(self) -> None:
        """
        Add the response for a successful login.
        """
        responses.add(
            method=responses.GET,
            url=self.MYURL + "resource/api/",
            body="{'status': 'ok'}",
            status=200,
            content_type="application/json",
            adding_headers={"Authorization": "Token " + self.MYTOKEN},
        )

    def _add_version_response(self) -> None:
        """
        Add the response for a successful login.
        """
        responses.add(
            method=responses.GET,
            url=self.MYURL + "resource/api/version",
            body='{"apiVersion":"20.1.76","buildTime":"2026-08-14T13:17:47Z","buildNumber":"a8a0997"'
            + ',"sw360Version":"20.1.0","gitBranch":"main"}',
            status=200,
            content_type="application/json",
        )

    @responses.activate
    def test_get_clearing_request(self) -> None:
        lib = SW360(self.MYURL, self.MYTOKEN, False)
        self._add_login_response()
        self._add_version_response()
        actual = lib.login_api()
        self.assertTrue(actual)

        responses.add(
            method=responses.GET,
            url=self.MYURL + "resource/api/clearingrequest/12345",
            body='{"id": "12345",\
              "requestedClearingDate": "2021-09-04",\
              "projectId": "007",\
              "clearingState": "NEW"}',  # noqa
            status=200,
            content_type="application/json",
            adding_headers={"Authorization": "Token " + self.MYTOKEN},
        )

        vendor = lib.get_clearing_request("12345")
        self.assertIsNotNone(vendor)
        if vendor:  # only for mypy
            self.assertEqual("2021-09-04", vendor["requestedClearingDate"])

    @responses.activate
    def test_get_clearing_request_for_project(self) -> None:
        lib = SW360(self.MYURL, self.MYTOKEN, False)
        self._add_login_response()
        self._add_version_response()
        actual = lib.login_api()
        self.assertTrue(actual)

        responses.add(
            method=responses.GET,
            url=self.MYURL + "resource/api/clearingrequest/project/12345",
            body='{"id": "12345",\
              "requestedClearingDate": "2021-09-04",\
              "projectId": "007",\
              "clearingState": "NEW"}',  # noqa
            status=200,
            content_type="application/json",
            adding_headers={"Authorization": "Token " + self.MYTOKEN},
        )

        vendor = lib.get_clearing_request_for_project("12345")
        self.assertIsNotNone(vendor)
        if vendor:  # only for mypy
            self.assertEqual("2021-09-04", vendor["requestedClearingDate"])


if __name__ == "__main__":
    unittest.main()
