# -------------------------------------------------------------------------------
# Copyright (c) 2020-2026 Siemens
# All Rights Reserved.
# Authors: thomas.graf@siemens.com
#
# Licensed under the MIT license.
# SPDX-License-Identifier: MIT
# -------------------------------------------------------------------------------

import os
import sys
import tempfile
import unittest
import warnings
from typing import IO, Any, List, Tuple
from unittest.mock import MagicMock, patch

import responses

sys.path.insert(1, "..")

from sw360 import SW360, SW360Error  # noqa: E402


class Sw360TestAttachments(unittest.TestCase):
    MYTOKEN = "MYTOKEN"
    MYURL = "https://my.server.com/"
    ERROR_MSG_NO_LOGIN = "Unable to login"

    def setUp(self) -> None:
        warnings.simplefilter("ignore", ResourceWarning)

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

    def _my_matcher(self) -> Any:
        """
        Helper method to display the JSON parameters of a REST call.
        """
        def display_json_params(request_body: Any) -> bool:
            print("MyMatcher:'" + request_body + "'")
            return True

        return display_json_params

    @responses.activate
    def test_get_attachment_infos_by_hash(self) -> None:
        lib = SW360(self.MYURL, self.MYTOKEN, False)
        lib.force_no_session = True
        self._add_login_response()
        actual = lib.login_api()
        self.assertTrue(actual)

        responses.add(
            method=responses.GET,
            url=self.MYURL + "resource/api/attachments?sha1=5f392efeb0934339fb6b0f3e021076db19fad164",  # noqa
            body='{"_embedded": {"sw360:attachments": [{"filename": "CLIXML_angular-10.0.7.xml", "sha1": "5f392efeb0934339fb6b0f3e021076db19fad164", "attachmentType": "COMPONENT_LICENSE_INFO_XML"}]}}',  # noqa
            status=200,
            content_type="application/json",
            adding_headers={"Authorization": "Token " + self.MYTOKEN},
        )

        data = lib.get_attachment_infos_by_hash("5f392efeb0934339fb6b0f3e021076db19fad164")
        self.assertIsNotNone(data)
        if data:  # only for mypy
            self.assertTrue("_embedded" in data)
            self.assertTrue("sw360:attachments" in data["_embedded"])
            att_info = data["_embedded"]["sw360:attachments"]
            self.assertTrue(len(att_info) > 0)
            self.assertEqual("5f392efeb0934339fb6b0f3e021076db19fad164", att_info[0]["sha1"])

    @responses.activate
    def test_get_attachment_infos_for_release(self) -> None:
        lib = SW360(self.MYURL, self.MYTOKEN, False)
        lib.force_no_session = True
        self._add_login_response()
        actual = lib.login_api()
        self.assertTrue(actual)

        responses.add(
            method=responses.GET,
            url=self.MYURL + "resource/api/releases/1234/attachments",  # noqa
            body='{"_embedded": {"sw360:attachments": [{"filename": "CLIXML.xml", "sha1": "ABCD", "attachmentType": "COMPONENT_LICENSE_INFO_XML", "_links": { "self": { "href": "https://sw360.siemens.com/resource/api/attachments/A123"}}}, {"filename": "angular.zip", "sha1": "EFGH", "attachmentType": "SOURCE", "_links": { "self": { "href": "https://sw360.siemens.com/resource/api/attachments/B123" } }}]}}',  # noqa
            status=200,
            content_type="application/json",
            adding_headers={"Authorization": "Token " + self.MYTOKEN},
        )

        attachments = lib.get_attachment_infos_for_release("1234")
        self.assertIsNotNone(attachments)
        self.assertTrue(len(attachments) > 0)
        self.assertEqual("ABCD", attachments[0]["sha1"])

    @responses.activate
    def test_get_attachment_infos_for_component(self) -> None:
        lib = SW360(self.MYURL, self.MYTOKEN, False)
        lib.force_no_session = True
        self._add_login_response()
        actual = lib.login_api()
        self.assertTrue(actual)

        responses.add(
            method=responses.GET,
            url=self.MYURL + "resource/api/components/1234/attachments",  # noqa
            body='{"_embedded": {"sw360:attachments": [{"filename": "angular.zip", "sha1": "EFGH", "attachmentType": "SOURCE", "_links": { "self": { "href": "https://sw360.siemens.com/resource/api/attachments/B123" } }}]}}',  # noqa
            status=200,
            content_type="application/json",
            adding_headers={"Authorization": "Token " + self.MYTOKEN},
        )

        attachments = lib.get_attachment_infos_for_component("1234")
        self.assertIsNotNone(attachments)
        self.assertTrue(len(attachments) > 0)

    @responses.activate
    def test_get_attachment_infos_for_project(self) -> None:
        lib = SW360(self.MYURL, self.MYTOKEN, False)
        lib.force_no_session = True
        self._add_login_response()
        actual = lib.login_api()
        self.assertTrue(actual)

        responses.add(
            method=responses.GET,
            url=self.MYURL + "resource/api/projects/1234/attachments",  # noqa
            body='{"_embedded": {"sw360:attachments": [{"filename": "angular.zip", "sha1": "EFGH", "attachmentType": "SOURCE", "_links": { "self": { "href": "https://sw360.siemens.com/resource/api/attachments/B123" } }}]}}',  # noqa
            status=200,
            content_type="application/json",
            adding_headers={"Authorization": "Token " + self.MYTOKEN},
        )

        attachments = lib.get_attachment_infos_for_project("1234")
        self.assertIsNotNone(attachments)
        self.assertTrue(len(attachments) > 0)

    @responses.activate
    def test_get_attachment_by_url(self) -> None:
        lib = SW360(self.MYURL, self.MYTOKEN, False)
        lib.force_no_session = True
        self._add_login_response()
        actual = lib.login_api()
        self.assertTrue(actual)

        responses.add(
            method=responses.GET,
            url=self.MYURL + "resource/api/releases/1234/attachments/5678",  # noqa
            body='{"_embedded": {"sw360:attachments": [{"filename": "angular.zip", "sha1": "EFGH", "attachmentType": "SOURCE", "_links": { "self": { "href": "https://sw360.siemens.com/resource/api/attachments/B123" } }}]}}',  # noqa
            status=200,
            content_type="application/json",
            adding_headers={"Authorization": "Token " + self.MYTOKEN},
        )

        attachments = lib.get_attachment_by_url(self.MYURL + "resource/api/releases/1234/attachments/5678")  # noqa
        self.assertIsNotNone(attachments)
        if attachments:  # only for mypy
            self.assertTrue(len(attachments) > 0)

    @responses.activate
    def test_download_release_attachment_no_resource_id(self) -> None:
        lib = SW360(self.MYURL, self.MYTOKEN, False)
        lib.force_no_session = True
        self._add_login_response()
        actual = lib.login_api()
        self.assertTrue(actual)

        with self.assertRaises(SW360Error) as context:
            lib.download_release_attachment("myfile.txt", "", "5678")

        self.assertEqual("No release id provided!", context.exception.message)

    @responses.activate
    def test_download_release_attachment_no_attachment_id(self) -> None:
        lib = SW360(self.MYURL, self.MYTOKEN, False)
        lib.force_no_session = True
        self._add_login_response()
        actual = lib.login_api()
        self.assertTrue(actual)

        with self.assertRaises(SW360Error) as context:
            lib.download_release_attachment("myfile.txt", "1234", "")

        self.assertEqual("No attachment id provided!", context.exception.message)

    @responses.activate
    def test_download_release_attachment(self) -> None:
        lib = SW360(self.MYURL, self.MYTOKEN, False)
        lib.force_no_session = True
        self._add_login_response()
        actual = lib.login_api()
        self.assertTrue(actual)

        responses.add(
            method=responses.GET,
            url=self.MYURL + "resource/api/releases/1234/attachments/5678",
            body='xxxx',
            status=200,
            content_type="application/text",
            adding_headers={"Authorization": "Token " + self.MYTOKEN},
        )

        tmpdir = tempfile.mkdtemp()
        filename = os.path.join(tmpdir, "test_attachment.txt")
        if os.path.exists(filename):
            os.remove(filename)

        self.assertFalse(os.path.exists(filename))
        lib.download_release_attachment(filename, "1234", "5678")
        self.assertTrue(os.path.exists(filename))
        os.remove(filename)
        os.removedirs(tmpdir)

    @responses.activate
    def test_download_release_attachment_404(self) -> None:
        lib = SW360(self.MYURL, self.MYTOKEN, False)
        lib.force_no_session = True
        self._add_login_response()
        actual = lib.login_api()
        self.assertTrue(actual)

        url = self.MYURL + "resource/api/releases/1234/attachments/5678"
        responses.add(
            method=responses.GET,
            url=url,
            body='xxxx',
            status=404,
            content_type="application/text",
            adding_headers={"Authorization": "Token " + self.MYTOKEN},
        )

        tmpdir = tempfile.mkdtemp()
        filename = os.path.join(tmpdir, "test_attachment.txt")
        if os.path.exists(filename):
            os.remove(filename)

        self.assertFalse(os.path.exists(filename))
        with self.assertRaises(SW360Error) as context:
            lib.download_release_attachment(filename, "1234", "5678")
        self.assertFalse(os.path.exists(filename))

        if not context.exception:
            self.assertTrue(False, "no exception")

        self.assertEqual(context.exception.url, url)
        if context.exception.response is None:
            self.assertTrue(False, "no response")
        else:
            self.assertEqual(context.exception.response.status_code, 404)

        os.removedirs(tmpdir)

    @responses.activate
    def test_download_project_attachment(self) -> None:
        lib = SW360(self.MYURL, self.MYTOKEN, False)
        lib.force_no_session = True
        self._add_login_response()
        actual = lib.login_api()
        self.assertTrue(actual)

        responses.add(
            method=responses.GET,
            url=self.MYURL + "resource/api/projects/1234/attachments/5678",
            body='xxxx',
            status=200,
            content_type="application/text",
            adding_headers={"Authorization": "Token " + self.MYTOKEN},
        )

        tmpdir = tempfile.mkdtemp()
        filename = os.path.join(tmpdir, "test_attachment.txt")
        if os.path.exists(filename):
            os.remove(filename)

        self.assertFalse(os.path.exists(filename))
        lib.download_project_attachment(filename, "1234", "5678")
        self.assertTrue(os.path.exists(filename))
        os.remove(filename)
        os.removedirs(tmpdir)

    @responses.activate
    def test_download_component_attachment(self) -> None:
        lib = SW360(self.MYURL, self.MYTOKEN, False)
        lib.force_no_session = True
        self._add_login_response()
        actual = lib.login_api()
        self.assertTrue(actual)

        responses.add(
            method=responses.GET,
            url=self.MYURL + "resource/api/components/1234/attachments/5678",
            body='xxxx',
            status=200,
            content_type="application/text",
            adding_headers={"Authorization": "Token " + self.MYTOKEN},
        )

        tmpdir = tempfile.mkdtemp()
        filename = os.path.join(tmpdir, "test_attachment.txt")
        if os.path.exists(filename):
            os.remove(filename)

        self.assertFalse(os.path.exists(filename))
        lib.download_component_attachment(filename, "1234", "5678")
        self.assertTrue(os.path.exists(filename))
        os.remove(filename)
        os.removedirs(tmpdir)

    @responses.activate
    def test_get_attachment(self) -> None:
        lib = SW360(self.MYURL, self.MYTOKEN, False)
        lib.force_no_session = True
        self._add_login_response()
        actual = lib.login_api()
        self.assertTrue(actual)

        responses.add(
            method=responses.GET,
            url=self.MYURL + "resource/api/attachments/1234",  # noqa
            body='{"_embedded": {"sw360:attachments": [{"filename": "angular.zip", "sha1": "EFGH", "attachmentType": "SOURCE", "_links": { "self": { "href": "https://sw360.siemens.com/resource/api/attachments/B123" } }}]}}',  # noqa
            status=200,
            content_type="application/json",
            adding_headers={"Authorization": "Token " + self.MYTOKEN},
        )

        attachments = lib.get_attachment("1234")
        self.assertIsNotNone(attachments)
        if attachments:  # only for mypy
            self.assertTrue(len(attachments) > 0)

    @responses.activate
    def test_upload_resource_attachment_no_resource_type(self) -> None:
        lib = SW360(self.MYURL, self.MYTOKEN, False)
        lib.force_no_session = True
        self._add_login_response()
        actual = lib.login_api()
        self.assertTrue(actual)

        _, filename = tempfile.mkstemp()
        self.assertTrue(os.path.exists(filename))
        with self.assertRaises(SW360Error) as context:
            lib._upload_resource_attachment("", "123", filename)

        self.assertTrue(context.exception.message.startswith("Invalid resource type provided!"))
        try:
            os.remove(filename)
        except OSError:
            # ignore
            pass

    @responses.activate
    def test_upload_attachment_file_does_not_exist(self) -> None:
        lib = SW360(self.MYURL, self.MYTOKEN, False)
        lib.force_no_session = True
        self._add_login_response()
        actual = lib.login_api()
        self.assertTrue(actual)

        filename = "_does_not_exist_filename.dat"
        self.assertFalse(os.path.exists(filename))
        with self.assertRaises(SW360Error) as context:
            lib.upload_release_attachment("1234", filename)

        self.assertTrue(context.exception.message.startswith("ERROR: file not found:"))

    @responses.activate
    def test_upload_release_attachment_no_release_id(self) -> None:
        lib = SW360(self.MYURL, self.MYTOKEN, False)
        lib.force_no_session = True
        self._add_login_response()
        actual = lib.login_api()
        self.assertTrue(actual)

        _, filename = tempfile.mkstemp()
        self.assertTrue(os.path.exists(filename))
        with self.assertRaises(SW360Error) as context:
            lib.upload_release_attachment("", filename)

        self.assertTrue(context.exception.message.startswith("No release id provided!"))
        try:
            os.remove(filename)
        except OSError:
            # ignore
            pass

    @responses.activate
    def test_upload_release_attachment(self) -> None:
        lib = SW360(self.MYURL, self.MYTOKEN, False)
        lib.force_no_session = True
        self._add_login_response()
        actual = lib.login_api()
        self.assertTrue(actual)

        responses.add(
            method=responses.POST,
            url=self.MYURL + "resource/api/releases/1234/attachments",  # noqa
            body='xxx',  # noqa
            status=200,
            content_type="application/json",
            adding_headers={"Authorization": "Token " + self.MYTOKEN},
        )

        _, filename = tempfile.mkstemp()
        self.assertTrue(os.path.exists(filename))
        lib.upload_release_attachment("1234", filename)
        try:
            os.remove(filename)
        except OSError:
            # ignore
            pass

    @responses.activate
    def test_upload_release_attachment_failed(self) -> None:
        lib = SW360(self.MYURL, self.MYTOKEN, False)
        lib.force_no_session = True
        self._add_login_response()
        actual = lib.login_api()
        self.assertTrue(actual)

        responses.add(
            method=responses.POST,
            url=self.MYURL + "resource/api/releases/1234/attachments",  # noqa
            body='{"timestamp": "2020-12-10T07:22:06.1685Z", "status": "500", "error": "Internal Server Error", "message": "forbidden"}',  # noqa
            status=500,
            content_type="application/json",
            adding_headers={"Authorization": "Token " + self.MYTOKEN},
        )

        _, filename = tempfile.mkstemp()
        self.assertTrue(os.path.exists(filename))

        with self.assertRaises(SW360Error) as context:
            lib.upload_release_attachment("1234", filename)

        try:
            os.remove(filename)
        except OSError:
            # ignore
            pass

        if not context.exception:
            self.assertTrue(False, "no exception")

        if context.exception.response is None:
            self.assertTrue(False, "no response")
        else:
            self.assertEqual(500, context.exception.response.status_code)
            if context.exception.details:
                self.assertEqual("500", context.exception.details["status"])
                self.assertEqual("Internal Server Error", context.exception.details["error"])
                self.assertEqual("forbidden", context.exception.details["message"])

    @responses.activate
    def test_upload_release_attachment_returns_202(self) -> None:
        lib = SW360(self.MYURL, self.MYTOKEN, False)
        lib.force_no_session = True
        self._add_login_response()
        actual = lib.login_api()
        self.assertTrue(actual)

        url = self.MYURL + "resource/api/releases/1234/attachments"
        body = '{"timestamp": "2020-12-10T07:22:06.1685Z",' \
            '"status": "202", "message": "Moderation request is created"}'
        responses.add(
            method=responses.POST,
            url=url,  # noqa
            body=body,  # noqa
            status=202,
            content_type="application/json",
            adding_headers={"Authorization": "Token " + self.MYTOKEN},
        )

        _, filename = tempfile.mkstemp()
        self.assertTrue(os.path.exists(filename))

        mocked_logger = MagicMock()
        with patch("sw360.attachments.logger", mocked_logger):
            lib.upload_release_attachment("1234", filename)
            mocked_logger.warning.assert_called_with(
                f'Attachment upload was accepted by {url} but might not be visible yet: {body}'
            )

        try:
            os.remove(filename)
        except OSError:
            # ignore
            pass

    @responses.activate
    def test_upload_component_attachment(self) -> None:
        lib = SW360(self.MYURL, self.MYTOKEN, False)
        lib.force_no_session = True
        self._add_login_response()
        actual = lib.login_api()
        self.assertTrue(actual)

        responses.add(
            method=responses.POST,
            url=self.MYURL + "resource/api/components/223355/attachments",  # noqa
            body='xxx',  # noqa
            status=200,
            content_type="application/json",
            adding_headers={"Authorization": "Token " + self.MYTOKEN},
        )

        _, filename = tempfile.mkstemp()
        self.assertTrue(os.path.exists(filename))
        lib.upload_component_attachment("223355", filename, upload_type="DOCUMENT")
        try:
            os.remove(filename)
        except OSError:
            # ignore
            pass

    @responses.activate
    def test_upload_project_attachment(self) -> None:
        lib = SW360(self.MYURL, self.MYTOKEN, False)
        lib.force_no_session = True
        self._add_login_response()
        actual = lib.login_api()
        self.assertTrue(actual)

        responses.add(
            method=responses.POST,
            url=self.MYURL + "resource/api/projects/666/attachments",  # noqa
            body='xxx',  # noqa
            status=200,
            content_type="application/json",
            adding_headers={"Authorization": "Token " + self.MYTOKEN},
        )

        _, filename = tempfile.mkstemp()
        self.assertTrue(os.path.exists(filename))
        lib.upload_project_attachment(
            "666", filename, upload_type="README_OSS", upload_comment="The new RDM!")
        try:
            os.remove(filename)
        except OSError:
            # ignore
            pass

    # ----- file handles must be closed ---------------------------------

    def _track_open(self, module: str) -> Tuple[Any, List[IO[Any]]]:
        """Patch `open` in the given sw360 module and record every file
        object it returns, so a test can check that all were closed."""
        handles: List[IO[Any]] = []
        real_open = open

        def tracking_open(*args: Any, **kwargs: Any) -> IO[Any]:
            handle = real_open(*args, **kwargs)
            handles.append(handle)
            return handle

        return patch(module + ".open", create=True, side_effect=tracking_open), handles

    def _logged_in_lib(self) -> SW360:
        lib = SW360(self.MYURL, self.MYTOKEN, False)
        lib.force_no_session = True
        self._add_login_response()
        self.assertTrue(lib.login_api())
        return lib

    @responses.activate
    def test_upload_resource_attachment_closes_file(self) -> None:
        lib = self._logged_in_lib()
        responses.add(
            method=responses.POST,
            url=self.MYURL + "resource/api/releases/1234/attachments",
            body="xxx",
            status=200,
        )

        with tempfile.TemporaryDirectory() as tmpdir:
            filename = os.path.join(tmpdir, "upload.txt")
            with open(filename, "w") as f:
                f.write("content")

            tracker, handles = self._track_open("sw360.attachments")
            with tracker:
                lib.upload_release_attachment("1234", filename)

        self.assertEqual(1, len(handles))
        self.assertTrue(handles[0].closed)

    @responses.activate
    def test_upload_resource_attachment_closes_file_on_error(self) -> None:
        lib = self._logged_in_lib()
        responses.add(
            method=responses.POST,
            url=self.MYURL + "resource/api/releases/1234/attachments",
            body="{}",
            status=500,
        )

        with tempfile.TemporaryDirectory() as tmpdir:
            filename = os.path.join(tmpdir, "upload.txt")
            with open(filename, "w") as f:
                f.write("content")

            tracker, handles = self._track_open("sw360.attachments")
            with tracker:
                with self.assertRaises(SW360Error):
                    lib.upload_release_attachment("1234", filename)

        self.assertEqual(1, len(handles))
        self.assertTrue(handles[0].closed)

    @responses.activate
    def test_upload_resource_file_closes_file(self) -> None:
        lib = self._logged_in_lib()
        responses.add(
            method=responses.POST,
            url=self.MYURL + "resource/api/attachments",
            json={"_embedded": {"sw360:attachments": [{
                "attachmentContentId": "abc",
                "filename": "upload.txt",
                "sha1": "123",
                "attachmentType": "SOURCE",
                "createdComment": "",
                "checkStatus": "NOTCHECKED",
            }]}},
            status=200,
        )

        with tempfile.TemporaryDirectory() as tmpdir:
            filename = os.path.join(tmpdir, "upload.txt")
            with open(filename, "w") as f:
                f.write("content")

            tracker, handles = self._track_open("sw360.base")
            with tracker:
                content = lib._upload_resource_file(filename)

        self.assertEqual("abc", content["attachmentContentId"])
        self.assertEqual(1, len(handles))
        self.assertTrue(handles[0].closed)

    @responses.activate
    def test_upload_resource_file_closes_file_on_error(self) -> None:
        lib = self._logged_in_lib()
        responses.add(
            method=responses.POST,
            url=self.MYURL + "resource/api/attachments",
            body="{}",
            status=500,
        )

        with tempfile.TemporaryDirectory() as tmpdir:
            filename = os.path.join(tmpdir, "upload.txt")
            with open(filename, "w") as f:
                f.write("content")

            tracker, handles = self._track_open("sw360.base")
            with tracker:
                with self.assertRaises(SW360Error):
                    lib._upload_resource_file(filename)

        self.assertEqual(1, len(handles))
        self.assertTrue(handles[0].closed)

    @responses.activate
    def test_download_attachment_closes_file(self) -> None:
        lib = self._logged_in_lib()
        responses.add(
            method=responses.GET,
            url=self.MYURL + "resource/api/releases/1234/attachments/5678",
            body="xxxx",
            status=200,
        )

        with tempfile.TemporaryDirectory() as tmpdir:
            filename = os.path.join(tmpdir, "download.txt")

            tracker, handles = self._track_open("sw360.attachments")
            with tracker:
                lib.download_release_attachment(filename, "1234", "5678")

            with open(filename) as f:
                self.assertEqual("xxxx", f.read())

        self.assertEqual(1, len(handles))
        self.assertTrue(handles[0].closed)


if __name__ == "__main__":
    unittest.main()
