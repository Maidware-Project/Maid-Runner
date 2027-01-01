# Copyright 2026 Maidware Project
# Distributed under the terms of the GPL-3.0-or-later license

EAPI=8

DESCRIPTION="Maid Runner - fast app/command launcher"
HOMEPAGE="https://github.com/Maidware-Project/Maid-Runner"
SRC_URI="https://github.com/Maidware-Project/Maid-Runner/archive/refs/tags/v${PV}.tar.gz -> ${P}.tar.gz"

LICENSE="GPL-3+"
SLOT="0"
KEYWORDS="~amd64"

RDEPEND="
	dev-lang/python
	dev-python/pyqt6
"

S="${WORKDIR}/Maid-Runner-${PV}"

src_install() {
	DESTDIR="${D}" bash install.sh --prefix=/usr --no-packages --no-config || die
}
