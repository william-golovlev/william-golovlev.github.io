# Runs CI's internal link/image check on Windows, where html-proofer's HTTP library (libcurl) won't load.
# External links are skipped, so the HTTP library is stubbed out.
# Usage: bundle exec jekyll build && bundle exec ruby _scripts/proof_local.rb _site
require "bundler/setup"
$LOADED_FEATURES << Gem.loaded_specs["typhoeus"].full_gem_path + "/lib/typhoeus.rb"
module Typhoeus; class Hydra; def initialize(*); end; end; class Request; end; class Response; end; module Config; end; end
require "html-proofer"
HTMLProofer.check_directory(ARGV[0] || "_site", disable_external: true, ignore_files: [/googlef/], enforce_https: false).run
