"""包名统一：新包 AllonsAdapter 可导入，旧包名 IdeauraAdapter 垫片兼容且指向同一对象。"""

import sys

import pytest


def test_new_package_importable():
    import AllonsAdapter as pkg
    from AllonsAdapter import IdeauraAdapter

    assert IdeauraAdapter.__name__ == "IdeauraAdapter"
    assert pkg.__version__
    assert "IdeauraAdapter" in pkg.__all__


def test_old_package_shim_reexport_identity():
    sys.modules.pop("IdeauraAdapter", None)
    with pytest.warns(DeprecationWarning, match="AllonsAdapter"):
        import IdeauraAdapter as old_pkg
    from AllonsAdapter import IdeauraAdapter as NewCls

    assert old_pkg.IdeauraAdapter is NewCls
    from IdeauraAdapter import IdeauraAdapter as ShimCls

    assert ShimCls is NewCls


def test_old_submodule_paths_alias_new_modules():
    sys.modules.pop("IdeauraAdapter", None)
    with pytest.warns(DeprecationWarning):
        import IdeauraAdapter  # noqa: F401
    import IdeauraAdapter.Converter
    import IdeauraAdapter.Core
    import AllonsAdapter.Converter
    import AllonsAdapter.Core

    assert IdeauraAdapter.Core is AllonsAdapter.Core
    assert IdeauraAdapter.Converter is AllonsAdapter.Converter

    from IdeauraAdapter.Converter import IdeauraConverter as OldConv
    from AllonsAdapter.Converter import IdeauraConverter as NewConv

    assert OldConv is NewConv