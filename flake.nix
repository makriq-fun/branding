{
  description = "krystall — visual identity system for the makriq GitHub profiles";

  inputs.nixpkgs.url = "github:NixOS/nixpkgs/nixos-unstable";

  outputs =
    { self, nixpkgs }:
    let
      systems = [
        "x86_64-linux"
        "aarch64-linux"
        "x86_64-darwin"
        "aarch64-darwin"
      ];
      forAllSystems = f: nixpkgs.lib.genAttrs systems (system: f nixpkgs.legacyPackages.${system});
    in
    {
      apps = forAllSystems (
        pkgs:
        let
          python = pkgs.python3.withPackages (ps: [ ps.playwright ]);
          browsers = pkgs.playwright-driver.browsers;
          run = name: runtime: script: {
            type = "app";
            program = "${pkgs.writeShellScriptBin name script}/bin/${name}";
          };
        in
        {
          build = run "krystall-build" python ''
            export PYTHONPATH="${PYTHONPATH:+$PYTHONPATH:}$PWD/src"
            exec ${python}/bin/python3 -m krystall build "$@"
          '';
          preview = run "krystall-preview" python ''
            export PYTHONPATH="${PYTHONPATH:+$PYTHONPATH:}$PWD/src"
            exec ${python}/bin/python3 -m krystall serve "$@"
          '';
          shots = run "krystall-shots" python ''
            export PLAYWRIGHT_BROWSERS_PATH="${browsers}"
            export PLAYWRIGHT_SKIP_BROWSER_DOWNLOAD=1
            exec ${python}/bin/python3 "$PWD/tools/shoot.py" "$@"
          '';
          sync = run "krystall-sync" python ''
            export PATH="${pkgs.git}/bin:${pkgs.gh}/bin:$PATH"
            export PYTHONPATH="${PYTHONPATH:+$PYTHONPATH:}$PWD/src"
            exec ${python}/bin/python3 -m krystall sync "$@"
          '';
        }
      );

      devShells = forAllSystems (
        pkgs:
        let
          python = pkgs.python3.withPackages (ps: [ ps.playwright ]);
        in
        {
          default = pkgs.mkShell {
            packages = [
              python
              pkgs.playwright-driver.browsers
              pkgs.librsvg
              pkgs.nodejs
              pkgs.git
              pkgs.jq
              pkgs.gh
            ];

            env = {
              PLAYWRIGHT_BROWSERS_PATH = "${pkgs.playwright-driver.browsers}";
              PLAYWRIGHT_SKIP_BROWSER_DOWNLOAD = "1";
            };

            shellHook = ''
              echo "krystall dev shell"
              echo "  python $(python --version | cut -d' ' -f2), rsvg-convert $(rsvg-convert --version | head -1 | cut -d' ' -f2)"
              echo "  nix run .#build    generate every asset and profile README"
              echo "  nix run .#preview  rebuild and serve the local contact sheet on :8788"
              echo "  nix run .#shots    screenshot pages with headless Chromium"
              echo "  nix run .#sync     publish the four profile repositories"
            '';
          };
        }
      );
    };
}
