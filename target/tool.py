#
#    Helper module to build macOS version of various source ports
#    Copyright (C) 2020-2026 Alexey Lysiuk
#
#    This program is free software: you can redistribute it and/or modify
#    it under the terms of the GNU General Public License as published by
#    the Free Software Foundation, either version 3 of the License, or
#    (at your option) any later version.
#
#    This program is distributed in the hope that it will be useful,
#    but WITHOUT ANY WARRANTY; without even the implied warranty of
#    MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
#    GNU General Public License for more details.
#
#    You should have received a copy of the GNU General Public License
#    along with this program.  If not, see <http://www.gnu.org/licenses/>.
#

import os
import subprocess

from aedi.state import BuildState
from aedi.target import base


class DosBoxXTarget(base.ConfigureMakeDependencyTarget):
    # Depends on autoconf, automake, freetype
    # TODO: fix absolute paths in bin/* and share/autoconf/autom4te.cfg
    def __init__(self):
        super().__init__('dosbox-x')

    def prepare_source(self, state: BuildState):
        state.download_source(
            'https://github.com/joncampbell123/dosbox-x/archive/refs/tags/dosbox-x-v2023.10.06.tar.gz',
            '65f756e29f9c9b898fdbd22b0cb9b3b24c6e3becb5dcda588aa20a3fde9539a5')

    def configure(self, state: BuildState):
        # Invoke MakeTarget.configure() explicitly to create symlinks needed for autoconf
        base.MakeTarget.configure(self, state)

        # Generate configure script with autoconf
        work_path = state.build_path / self.src_root
        subprocess.run(('./autogen.sh',), check=True, cwd=work_path, env=state.environment)

        opts = state.options
        opts['--disable-libfluidsynth'] = None  # TODO: Resolve conflict with internal FLAC codec
        opts['--disable-libslirp'] = None  # TODO: Add slirp target
        opts['--enable-sdl2'] = None

        # Run generated configure script
        super().configure(state)


class DzipTarget(base.CMakeStaticDependencyTarget):
    def __init__(self):
        super().__init__('dzip')

    def prepare_source(self, state: BuildState):
        state.download_source(
            'https://github.com/kugelrund/dzip/archive/refs/tags/v3.2.tar.gz',
            '7f7b80c3393232735a57cde0243e00923bbc16ea07daaa308e0ce1e3641bb93a')


class EricWToolsTarget(base.CMakeStaticDependencyTarget):
    def __init__(self):
        super().__init__('ericw-tools')

    def prepare_source(self, state: BuildState):
        state.download_source(
            'https://github.com/ericwa/ericw-tools/archive/refs/tags/v0.18.1.tar.gz',
            '97790e742d4c06f2e4285d96ada597bb3c95a2623b8c5e67a14753d9735d4564',
            patches='ericw-tools-hardcode-version')


class GlslangTarget(base.CMakeSharedDependencyTarget):
    def __init__(self):
        super().__init__('glslang')

    def prepare_source(self, state: BuildState):
        state.download_source(
            'https://github.com/KhronosGroup/glslang/archive/refs/tags/16.7.0.tar.gz',
            '68b6beb0d4575fdac61b0530a46a427993543124f751fd08954048b4bf6ec04e')

    def configure(self, state: BuildState):
        args = ('python3', 'update_glslang_sources.py')
        subprocess.run(args, check=True, cwd=state.source, env=state.environment)

        opts = state.options
        opts['ENABLE_CTEST'] = 'NO'
        opts['SPIRV_TOOLS_BUILD_STATIC'] = 'NO'

        super().configure(state)


class ImageMagickTarget(base.ConfigureMakeStaticDependencyTarget):
    # TODO: Remove absolute paths from various files inside bin and lib directories

    def __init__(self):
        super().__init__('imagemagick')

    def prepare_source(self, state: BuildState):
        state.download_source(
            'https://imagemagick.org/archive/releases/ImageMagick-7.1.2-7.tar.xz',
            '9bcbd4b70f70c9592307e19e875f5ec147e2a84ae9a36a297a76cafff18308d4')

    def detect(self, state: BuildState) -> bool:
        return state.has_source_file('magick.sh.in')

    def configure(self, state):
        state.environment['LDFLAGS'] = '-lsharpyuv'  # webp dependency isn't pulled
        state.options['--without-magick-plus-plus'] = None

        super().configure(state)


class JpegoptimTarget(base.CMakeTarget):
    def __init__(self):
        super().__init__('jpegoptim')

    def prepare_source(self, state: BuildState):
        state.download_source(
            'https://github.com/tjko/jpegoptim/releases/download/v1.5.7/jpegoptim-1.5.7.tar.gz',
            '2a445c03ec6cd9d0b2474ae2db039ff0a54554ebcf44e69e41d86c3e821dae92')

    def configure(self, state: BuildState):
        state.options['USE_MOZJPEG'] = 'NO'
        super().configure(state)

    def post_build(self, state: BuildState):
        self.copy_to_bin(state)


class OptiPngTarget(base.CMakeStaticDependencyTarget):
    def __init__(self):
        super().__init__('optipng')

    def prepare_source(self, state: BuildState):
        state.download_source(
            'https://sourceforge.net/projects/optipng/files/OptiPNG/optipng-7.9.1/optipng-7.9.1.tar.gz',
            'c2579be58c2c66dae9d63154edcb3d427fef64cb00ec0aff079c9d156ec46f29')

    def configure(self, state: BuildState):
        opts = state.options
        opts['MINITIFF_BUILD_TESTS'] = 'NO'
        opts['GIFREAD_BUILD_TESTS'] = 'NO'
        opts['OPTIPNG_BUILD_TESTS'] = 'NO'
        opts['OPTIPNG_USE_SYSTEM_LIBS'] = 'YES'

        super().configure(state)

    def post_build(self, state: BuildState):
        super().post_build(state)

        # Executable permissions were lost during install phase
        os.chmod(state.install_path / 'bin/optipng', 0o757)


class PngcheckTarget(base.CMakeStaticDependencyTarget):
    def __init__(self):
        super().__init__('pngcheck')

    def prepare_source(self, state: BuildState):
        state.download_source(
            'https://github.com/pnggroup/pngcheck/archive/refs/tags/v4.0.1.tar.gz',
            'a24ac2348efca5895e9d6f53fd316f3d5c409ab92a74b2b8106541759304da53')


class QPakManTarget(base.CMakeTarget):
    def __init__(self):
        super().__init__('qpakman')

    def prepare_source(self, state: BuildState):
        state.download_source(
            'https://github.com/bunder/qpakman/archive/refs/tags/v0.67.tar.gz',
            '0b2cfc0e66a6ea3f0e332409254e06f78f5bb9b47f6b134b90681468d701d421')

    def post_build(self, state: BuildState):
        self.copy_to_bin(state)
