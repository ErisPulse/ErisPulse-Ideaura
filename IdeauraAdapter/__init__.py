"""旧包名 ``IdeauraAdapter`` 兼容垫片。

包目录已更名为 ``AllonsAdapter``；本包将旧导入路径别名到新包，
并将在下个大版本移除。请迁移到 ``from AllonsAdapter import IdeauraAdapter``。
"""

import sys
import warnings

from AllonsAdapter import IdeauraAdapter, __version__
from AllonsAdapter import Converter, Core

warnings.warn(
    "包名 IdeauraAdapter 已更名为 AllonsAdapter，旧导入路径将在下个大版本移除；"
    "请改用 `from AllonsAdapter import IdeauraAdapter`。",
    DeprecationWarning,
    stacklevel=2,
)

sys.modules[__name__ + ".Converter"] = Converter
sys.modules[__name__ + ".Core"] = Core

__all__ = ["IdeauraAdapter", "__version__"]