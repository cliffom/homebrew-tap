class TurboGo < Formula
  desc "Keyboard-driven terminal IDE for Go"
  homepage "https://github.com/cliffom/turbo-go"
  url "https://github.com/cliffom/turbo-go/releases/download/v0.26.0/turbo-go-darwin-arm64.tar.gz"
  version "0.26.0"
  sha256 "f22e2b853a57058d542ae2bea30b59ead42474f7f92d81a7b483115e1d3b8f2c"
  license "MIT"

  depends_on arch: :arm64
  depends_on :macos

  def install
    prefix.install "LICENSE"
    libexec.install_symlink prefix/"LICENSE"
    libexec.install Dir["*"]
    # tgo finds its SDK, debugger, language server and graphics next to the executable.
    bin.write_exec_script libexec/"tgo"
  end

  test do
    assert_match "usage: tgo", shell_output("#{bin}/tgo --help 2>&1")
    assert_path_exists libexec/"graphics.zip"
    assert_path_exists libexec/"graphics.zip.sha256"
    assert_path_exists libexec/"gopls"
    assert_path_exists libexec/"dlv"

    ENV["GOTOOLCHAIN"] = "local"
    ENV["GOROOT"] = libexec/"go"
    ENV["GOPROXY"] = "off"
    (testpath/"hello.go").write 'package main; func main() { println("Hello, Turbo Go!") }'
    assert_match "Hello, Turbo Go!", shell_output("#{libexec}/go/bin/go run hello.go 2>&1")
  end
end
