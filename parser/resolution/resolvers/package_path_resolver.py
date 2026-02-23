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


def resolve_package_share_path(package_name: str) -> str | None:
    """
    Resolve the actual filesystem path for a ROS 2 package share directory.
    
    Args:
        package_name: The name of the ROS 2 package
        
    Returns:
        The resolved path as a string, or None if the package cannot be found
    """
    try:
        from ament_index_python.packages import get_package_share_directory
        
        resolved_path = get_package_share_directory(package_name)
        return resolved_path
    except ImportError:
        warnings.warn(
            f"ament_index_python not available - cannot resolve package path for '{package_name}'"
        )
        return None
    except Exception as e:
        warnings.warn(
            f"Failed to resolve package share directory for '{package_name}': {e}"
        )
        return None
