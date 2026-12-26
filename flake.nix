{
  description = "ultra-coins-blog";
  inputs = {
    nixpkgs.url = "github:NixOS/nixpkgs/nixpkgs-unstable";
    flake-utils.url = "github:numtide/flake-utils";
  };

  outputs =
    inputs:
    inputs.flake-utils.lib.eachDefaultSystem (
      system:
      let
        pkgs = inputs.nixpkgs.legacyPackages.${system};
      in
      {
        devShells.default =
          with pkgs;
          mkShell {
            buildInputs = [
              zola
              # scripts/smoke-test.sh
              agent-browser
              static-web-server
              curl
              # og/generate.py (OGP images of articles)
              (python3.withPackages (ps: [ ps.pillow ]))
              # lefthook.yml (checks before each commit)
              lefthook
              nixfmt
              shellcheck
              actionlint
              gitleaks
            ];
            shellHook = ''
              if [ -z "''${CI:-}" ] && [ -f lefthook.yml ]; then
                lefthook install >/dev/null
              fi
            '';
          };
      }
    );
}
