class Chessportable < Formula
  desc "12-language pure-Python CLI chess suite with 30 bots, 6 variants, LAN 2P & UCI"
  homepage "https://github.com/GenzPx/chessportable"
  url "https://github.com/GenzPx/chessportable/archive/refs/tags/v4.0.0.tar.gz"
  license "MIT"

  depends_on "python@3.12"

  def install
    libexec.install "chessportable"
    (bin/"chessportable").write <<~EOS
      #!/bin/sh
      export PYTHONPATH="#{libexec}${PYTHONPATH:+:$PYTHONPATH}"
      exec "#{Formula["python@3.12"].opt_bin}/python3" -m chessportable "$@"
    EOS
  end

  test do
    assert_match "chessportable 4.0.0", shell_output("#{bin}/chessportable --version")
  end
end
