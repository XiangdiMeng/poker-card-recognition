# -*- coding: utf-8 -*-
"""
conftest.py - 在测试收集前处理环境兼容性问题。

Handles OpenCV import issues in CI environments where the headless
package may ship typing stubs that reference unavailable sub-modules.
"""

import sys
import importlib
from unittest.mock import MagicMock


def _ensure_cv2():
    """Try to import cv2; if it fails due to typing stubs, patch and retry."""
    try:
        import cv2  # noqa: F401
    except (AttributeError, ImportError):
        # Remove any partially-loaded cv2 modules
        to_remove = [k for k in sys.modules if k == "cv2" or k.startswith("cv2.")]
        for k in to_remove:
            del sys.modules[k]

        # Stub out the problematic cv2.typing module so bootstrap succeeds
        sys.modules["cv2.typing"] = MagicMock()
        import cv2  # noqa: F401  -- retry


_ensure_cv2()
