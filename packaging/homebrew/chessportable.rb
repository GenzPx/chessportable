class Chessportable < Formula
  desc "Pure-Python CLI chess suite with 30 bots, 6 variants, LAN 2P & UCI engine"
  homepage "https://github.com/GenzPx/chessportable"
  url "https://github.com/GenzPx/chessportable/archive/refs/tags/v3.5.0.tar.gz"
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
    assert_match "chessportable 3.5.0", shell_output("#{bin}/chessportable --version")
  end
end
