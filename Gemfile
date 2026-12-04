source "https://rubygems.org"

# Same versions GitHub Pages uses to build the live site.
gem "github-pages", group: :jekyll_plugins

# Needed for `bundle exec jekyll serve` on Ruby 3+.
gem "webrick"

# Link checker used by the GitHub Action (and locally: see README).
group :test do
  gem "html-proofer", "~> 5.0"
end

# Windows has no built-in timezone database.
gem "tzinfo-data", platforms: [:windows, :jruby]
