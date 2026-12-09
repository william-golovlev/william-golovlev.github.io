# Checks posts and data files for the mistakes that quietly break the site.
# Runs in GitHub Actions on every push (see .github/workflows/site-check.yml).
# Run locally:  ruby _scripts/check_content.rb
#
# To allow a new blog category, add it to CATEGORIES here AND in .pages.yml.

require "yaml"
require "date"

CATEGORIES = ["AI/ML", "AI Engineering", "AI Ethics", "Data Engineering", "Projects", "Career & Tech"].freeze
STYLES = %w[huggingface app neon pixel sms plugin map plain].freeze
PROJECT_CATS = %w[ai apps games].freeze

ROOT = File.expand_path("..", __dir__)
errors = []
warnings = []
pinned = [] # posts with pinned: true (blog hero)

def asset_exists?(path)
  return true if path.nil? || path.to_s.empty? || path.to_s.include?("://")
  File.exist?(File.join(ROOT, path.to_s.sub(%r{\A/}, "")))
end

def load_yaml(text)
  YAML.safe_load(text, permitted_classes: [Date, Time], aliases: true)
end

# ---------- Posts ----------
slugs = {}
Dir[File.join(ROOT, "_posts", "*")].sort.each do |file|
  name = File.basename(file)
  where = "_posts/#{name}"

  unless name =~ /\A(\d{4}-\d{2}-\d{2})-([a-zA-Z0-9-]+)\.(md|markdown)\z/
    errors << "#{where}: filename must look like 2027-01-31-my-post.md (lowercase, dashes, no spaces)"
    next
  end
  slug = Regexp.last_match(2)
  errors << "#{where}: another post already uses the URL /blog/#{slug}/ (#{slugs[slug]})" if slugs[slug]
  slugs[slug] = name

  text = File.read(file, encoding: "utf-8")
  m = text.match(/\A---\s*\n(.*?)\n---\s*\n/m)
  unless m
    errors << "#{where}: missing front matter (the block between --- lines at the top)"
    next
  end

  begin
    fm = load_yaml(m[1]) || {}
  rescue Psych::SyntaxError => e
    errors << "#{where}: front matter isn't valid YAML (#{e.message.lines.first.strip}). Often a title with a colon that needs quotes."
    next
  end

  errors << "#{where}: missing 'title'" if fm["title"].to_s.strip.empty?
  # The Post helper (.github/workflows/post-helper.yml) fills these about a minute after a save,
  # so a fresh post without them is expected, not broken.
  %w[date description image category].each do |key|
    warnings << "#{where}: no '#{key}' yet (the Post helper fills it in)" if fm[key].nil? || fm[key].to_s.strip.empty?
  end
  Array(fm["related"]).each do |r|
    warnings << "#{where}: related post '#{r}' doesn't exist" unless Dir[File.join(ROOT, "_posts", "*-#{r}.md")].any?
  end
  if fm["category"] && !CATEGORIES.include?(fm["category"])
    errors << "#{where}: category '#{fm['category']}' isn't one of: #{CATEGORIES.join(', ')}"
  end
  errors << "#{where}: use 'category:' (one), not 'categories:'" if fm.key?("categories")
  errors << "#{where}: image #{fm['image']} doesn't exist" unless asset_exists?(fm["image"])
  errors << "#{where}: thumb #{fm['thumb']} doesn't exist" if fm["thumb"] && !asset_exists?(fm["thumb"])
  if fm["date"] && !fm["date"].to_s.strip.empty?
    begin
      fm["date"].is_a?(String) ? DateTime.parse(fm["date"]) : fm["date"]
    rescue ArgumentError
      errors << "#{where}: date '#{fm['date']}' can't be read. Use 2027-01-31 12:00:00 -0800"
    end
  end
  warnings << "#{where}: description is long (#{fm['description'].length} chars); Google cuts off around 160" if fm["description"].to_s.length > 200
  warnings << "#{where}: no tags" if fm["tags"].nil? || fm["tags"].to_s.strip.empty? || fm["tags"] == []
  warnings << "#{where}: contains 'TODO'" if text.include?("TODO")
  pinned << where if fm["pinned"] == true

  # Images referenced in the body
  text.scan(/!\[[^\]]*\]\((\/assets\/[^)\s]+)/).flatten.each do |img|
    errors << "#{where}: body image #{img} doesn't exist" unless asset_exists?(img)
  end
end

warnings << "#{pinned.size} posts are pinned (#{pinned.join(', ')}); only the first (newest) shows. Unpin the others." if pinned.size > 1

# ---------- Projects ----------
begin
  projects = load_yaml(File.read(File.join(ROOT, "_data", "projects.yml"), encoding: "utf-8")) || []
  projects.each_with_index do |p, i|
    where = "_data/projects.yml ##{i + 1} (#{p['name'] || 'no name'})"
    %w[name style description].each { |k| errors << "#{where}: missing '#{k}'" if p[k].to_s.strip.empty? }
    errors << "#{where}: needs a 'url' (live demo), a 'writeup' (case study), or a 'status' (e.g. In development)" if p["url"].to_s.strip.empty? && p["writeup"].to_s.strip.empty? && p["status"].to_s.strip.empty?
    errors << "#{where}: style '#{p['style']}' must be one of #{STYLES.join(', ')}" if p["style"] && !STYLES.include?(p["style"])
    Array(p["category"]).each do |c|
      errors << "#{where}: category '#{c}' must be one of #{PROJECT_CATS.join(', ')}" unless PROJECT_CATS.include?(c)
    end
    if p["accent"] && p["accent"] !~ /\A#[0-9a-fA-F]{6}\z/
      errors << "#{where}: accent '#{p['accent']}' must be a 6-digit hex color like #5856d6"
    end
    errors << "#{where}: icon #{p['icon']} doesn't exist" unless asset_exists?(p["icon"])
    if p["writeup"] && !p["writeup"].include?("://")
      slug = p["writeup"][%r{\A/blog/([^/]+)/?\z}, 1]
      if slug.nil?
        errors << "#{where}: writeup should look like /blog/post-slug/"
      elsif !slugs.key?(slug)
        errors << "#{where}: writeup #{p['writeup']} doesn't match any post in _posts/"
      end
    end
    errors << "#{where}: app style needs an 'icon' image" if p["style"] == "app" && p["icon"].to_s.empty?
    if p["scene"] && !File.exist?(File.join(ROOT, "_includes/scenes/#{p['scene']}.html"))
      scenes = Dir[File.join(ROOT, "_includes/scenes/*.html")].map { |f| File.basename(f, ".html") }
      errors << "#{where}: scene '#{p['scene']}' doesn't exist. Use one of: #{scenes.join(', ')}"
    end
    if p["space"] && p["space"] !~ %r{\A[\w.-]+/[\w.-]+\z}
      errors << "#{where}: space should look like owner/space-name (no https://)"
    end
    if p["source"] && p["source"] !~ %r{\Ahttps?://}
      errors << "#{where}: source should be a full link starting with https://"
    end
    slug = p["name"].to_s.downcase.gsub(/[^a-z0-9]+/, "-").gsub(/\A-|-\z/, "")
    shots = Dir[File.join(ROOT, "assets", "projects", "screenshots", "#{slug}.{png,jpg,jpeg,webp}")]
    if shots.empty?
      warnings << "#{where}: no screenshot yet (add assets/projects/screenshots/#{slug}.png)"
    elsif shots.size > 1
      errors << "#{where}: #{shots.size} screenshots (#{shots.map { |f| File.basename(f) }.join(', ')}); delete the old one"
    end
  end
  featured = projects.count { |p| p["featured"] }
  warnings << "_data/projects.yml: #{featured} featured projects; 3 at most looks best" if featured > 3
rescue Psych::SyntaxError => e
  errors << "_data/projects.yml isn't valid YAML: #{e.message.lines.first.strip}"
end

# ---------- Profile ----------
begin
  profile = load_yaml(File.read(File.join(ROOT, "_data", "profile.yml"), encoding: "utf-8")) || {}
  %w[headline current_role current_company bio].each do |k|
    errors << "_data/profile.yml: missing '#{k}'" if profile[k].to_s.strip.empty?
  end
  Array(profile["experience"]).each_with_index do |job, i|
    %w[title company].each { |k| errors << "_data/profile.yml experience ##{i + 1}: missing '#{k}'" if job[k].to_s.strip.empty? }
  end
rescue Psych::SyntaxError => e
  errors << "_data/profile.yml isn't valid YAML: #{e.message.lines.first.strip}"
end

# ---------- Radio ----------
RADIO_STATIONS = %w[balearic psychill chillout-trance deep-house velvet-lounge].freeze # each has a look in radio/index.html
begin
  radio = load_yaml(File.read(File.join(ROOT, "_data", "radio.yml"), encoding: "utf-8")) || {}
  stations = Array(radio["stations"])
  errors << "_data/radio.yml: no stations" if stations.empty?
  stations.each_with_index do |st, si|
    sw = "_data/radio.yml station ##{si + 1} (#{st['name']})"
    unless RADIO_STATIONS.include?(st["id"])
      errors << "#{sw}: id must be one of #{RADIO_STATIONS.join(', ')} (each id has its own design). New genre? Add a design in radio/index.html first."
    end
    errors << "#{sw}: missing name" if st["name"].to_s.strip.empty?
    Array(st["tracks"]).each_with_index do |t, i|
      where = "#{sw} track ##{i + 1} (#{t['title']})"
      errors << "#{where}: missing title" if t["title"].to_s.strip.empty?
      if t["file"].to_s.strip.empty?
        errors << "#{where}: missing file (the audio file's name in assets/radio/)"
      elsif !File.exist?(File.join(ROOT, "assets", "radio", File.basename(t["file"].to_s)))
        errors << "#{where}: assets/radio/#{t['file']} doesn't exist. Upload it there (mp3) or fix the name."
      end
      if t["youtube"] && t["youtube"].to_s !~ /\A[\w-]{11}\z/
        errors << "#{where}: youtube should be just the 11-character id (the part after watch?v=), not the whole link"
      end
    end
  end
rescue Errno::ENOENT
  errors << "_data/radio.yml is missing (the /radio/ page needs it)"
rescue Psych::SyntaxError => e
  errors << "_data/radio.yml isn't valid YAML: #{e.message.lines.first.strip}"
end

errors << "assets/resume.pdf is missing" unless File.exist?(File.join(ROOT, "assets", "resume.pdf"))

# ---------- Icon font subset (head.html loads only listed Material Symbols) ----------
head = File.read(File.join(ROOT, "_includes", "head.html"))
listed = head[/capture icon_list %\}([^{]*)/, 1].to_s.split
profile_icons = (YAML.safe_load(File.read(File.join(ROOT, "_data", "profile.yml"))) || {})["links"].to_a.map { |l| l["icon"] }.compact rescue []
Dir.glob(File.join(ROOT, "{*.html,blog/*.html,radio/*.html,_includes/**/*.html,_layouts/*.html}")).each do |f|
  File.read(f).scan(/material-symbols-outlined[^>]*>\s*([a-z0-9_]+)\s*</).flatten.uniq.each do |name|
    next if listed.include?(name) || profile_icons.include?(name)
    errors << "#{f.sub(ROOT + '/', '')}: icon '#{name}' isn't in the icon list in _includes/head.html (add it there or it shows as text)"
  end
end

# ---------- Report ----------
warnings.each { |w| puts "warning: #{w}" }
if errors.empty?
  puts "Content check passed (#{slugs.size} posts, #{projects&.size || 0} projects)."
else
  errors.each { |e| puts "ERROR: #{e}" }
  puts "\n#{errors.size} problem(s). Fix them and push again."
  exit 1
end
