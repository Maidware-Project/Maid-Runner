class MaidRunner < Formula
  desc "Qt launcher and search interface for apps, files, commands, and the web"
  homepage "https://github.com/Maidware-Project/Maid-Runner"
  url "https://github.com/Maidware-Project/Maid-Runner/archive/refs/tags/v1.1.11.tar.gz"
  # TODO: replace with the v1.1.11 tarball sha256 after the tag is pushed.
  sha256 "0000000000000000000000000000000000000000000000000000000000000000"
  license "GPL-3.0-or-later"
  head "https://github.com/Maidware-Project/Maid-Runner.git", branch: "main"

  depends_on "pyqt"
  depends_on "python@3.15"

  def install
    pkg = libexec/"maid-runner"
    pkg.install "src/maid_runner"

    scripts = libexec/"maid-runner-bin"
    scripts.install "bin/maid-runner", "bin/maid-scroll"
    bin.install "bin/maid-suite-update"

    python = formula_opt_bin("python@3.15")/"python3.15"

    (bin/"maid-runner").write <<~SH
      #!/bin/sh
      export MAID_RUNNER_LIB="#{opt_libexec}/maid-runner"
      export MAID_RUNNER_PYTHON="#{python}"
      exec "#{opt_libexec}/maid-runner-bin/maid-runner" "$@"
    SH
    (bin/"maid-runner").chmod 0755

    (bin/"maid-scroll").write <<~SH
      #!/bin/sh
      export MAID_RUNNER_LIB="#{opt_libexec}/maid-runner"
      export MAID_RUNNER_PYTHON="#{python}"
      exec "#{opt_libexec}/maid-runner-bin/maid-scroll" "$@"
    SH
    (bin/"maid-scroll").chmod 0755

    pkgshare.install "themes"

    return unless OS.linux?

    (share/"applications").install "desktop/maid-runner.desktop",
                                   "desktop/maid-suite-update.desktop"
    inreplace share/"applications/maid-runner.desktop",
              "@HOME@/.local/bin/maid-runner", "#{opt_bin}/maid-runner"
    inreplace share/"applications/maid-suite-update.desktop",
              "@HOME@/.local/bin/maid-suite-update", "#{opt_bin}/maid-suite-update"
  end

  test do
    assert_match version.to_s, shell_output("#{bin}/maid-runner --version")
    ENV["XDG_CONFIG_HOME"] = testpath
    assert_match "tokyo", shell_output("#{bin}/maid-scroll current")
  end
end
