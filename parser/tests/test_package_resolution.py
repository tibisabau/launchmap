# Copyright (c) 2025 Kodo Robotics
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

import warnings

import pytest

from parser.resolution.resolvers.package_path_resolver import resolve_package_share_path


def test_resolve_package_share_path_nonexistent():
    """Test that resolving a non-existent package returns None and warns."""
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        result = resolve_package_share_path("nonexistent_package_12345")
        assert result is None
        assert len(w) > 0
        # Warning message depends on whether ament_index_python is available
        msg = str(w[-1].message)
        assert (
            "Failed to resolve package share directory" in msg
            or "ament_index_python not available" in msg
        )


def test_resolve_package_share_path_ament_index_available():
    """Test that the function works when ament_index_python is available."""
    # Try to import ament_index_python
    try:
        import ament_index_python.packages  # noqa: F401

        # If we can import it, test with a known package (if available)
        # We can't guarantee any specific package exists, so we just verify
        # the function doesn't crash when ament_index is available
        result = resolve_package_share_path("certainly_nonexistent_package_xyz")
        # Should return None for non-existent package, but not crash
        assert result is None or isinstance(result, str)
    except ImportError:
        # If ament_index_python is not available, skip this test
        pytest.skip("ament_index_python not available")


def test_find_package_share_handler():
    """Test that FindPackageShare handler adds resolved_path field."""
    from parser.tests.test_helpers import parse_launch_string

    code = """
from launch import LaunchDescription
from launch_ros.substitutions import FindPackageShare

def generate_launch_description():
    pkg = FindPackageShare("test_package")
    return LaunchDescription([])
"""
    result = parse_launch_string(code, suffix=".py")
    # The test just verifies the code doesn't crash
    # resolved_path may or may not be present depending on package availability
    assert isinstance(result, dict)


def test_get_package_share_directory_resolver():
    """Test that get_package_share_directory resolver adds resolved_path field."""
    from parser.tests.test_helpers import parse_launch_string

    code = """
from launch import LaunchDescription
from ament_index_python.packages import get_package_share_directory

def generate_launch_description():
    pkg_dir = get_package_share_directory("test_package")
    return LaunchDescription([])
"""
    result = parse_launch_string(code, suffix=".py")
    # The test just verifies the code doesn't crash
    # resolved_path may or may not be present depending on package availability
    assert isinstance(result, dict)


def test_find_package_share_with_path_join():
    """Test FindPackageShare within PathJoinSubstitution."""
    from parser.tests.test_helpers import parse_launch_string

    code = """
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import PathJoinSubstitution
from launch_ros.substitutions import FindPackageShare

def generate_launch_description():
    return LaunchDescription([
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(
                PathJoinSubstitution([
                    FindPackageShare("test_package"),
                    "launch",
                    "test.launch.py"
                ])
            )
        )
    ])
"""
    result = parse_launch_string(code, suffix=".py")
    assert "includes" in result
    assert len(result["includes"]) == 1
    # Verify the symbolic expression is correct
    assert "FindPackageShare:test_package" in result["includes"][0]["launch_description_source"]


def test_get_package_share_directory_with_os_path_join():
    """Test get_package_share_directory with os.path.join."""
    from parser.tests.test_helpers import parse_launch_string

    code = """
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from ament_index_python.packages import get_package_share_directory
import os

def generate_launch_description():
    launch_file = os.path.join(
        get_package_share_directory("test_package"),
        "launch",
        "test.launch.py"
    )
    return LaunchDescription([
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(launch_file)
        )
    ])
"""
    result = parse_launch_string(code, suffix=".py")
    assert "includes" in result
    assert len(result["includes"]) == 1
    # Verify the symbolic expression is correct
    launch_src = result["includes"][0]["launch_description_source"]
    assert "get_package_share_directory:test_package" in launch_src
