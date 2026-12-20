# What is still needed from you before submitting (about 45-60 minutes)

## A. Upload to GitHub (5 minutes)
Option 1 - website: github.com > New repository > name `maven-fuzzy-factory-analysis` (Public) > Create > "uploading an existing file" > drag in the CONTENTS of the folder > Commit.
The two big files (`website_sessions.csv`, `website_pageviews.csv`, about 48 MB each) are under GitHub's 100 MB limit, but the website upload limit is 25 MB per file, so use Option 2 for those.

Option 2 - Git (recommended):
```
cd maven-fuzzy-factory-analysis
git init
git add .
git commit -m "Week 2: Maven Fuzzy Factory analysis (AnalystLab Africa)"
git branch -M main
git remote add origin https://github.com/abdirahimshueb-data/maven-fuzzy-factory-analysis.git
git push -u origin main
```
(create the empty repo on GitHub first; sign in when asked).
If you do not want the 96 MB of data in the repo, add `data/cleaned/website_pageviews.csv` to a `.gitignore` file; the README explains how to regenerate it.

## B. Power BI (30-40 minutes)  -> `.pbix` deliverable
Follow `powerbi/03_build_guide.md`. Save as `powerbi/MavenFuzzyFactory_Dashboard.pbix` and push it to GitHub.

## C. Screenshots to take
1. Power BI dashboard, full page (no slicer selected) and one with a slicer applied (Year 2014 / Device mobile).
2. Power BI model view showing the relationships.
3. Your SQL tool (MySQL Workbench) with the query results for Q1-Q10 (or screenshot `results/` outputs).
4. GitHub repository page after upload.
5. LinkedIn post and X post once published.

## D. Video (5-10 minutes)
Use `docs/video_script.md`. Upload to YouTube (unlisted) or Google Drive and submit the link.

## E. Posts
`docs/social_posts.md`: publish on LinkedIn (tag AnalystLab Africa) and X (tag @analystlabafric), both with #AnalystLabAfrica.

## F. Submit
Open the official AnalystLab Africa Week 2 Submission Form (Sunday 11:59 PM WAT) and attach: GitHub link, .pbix, report PDF, video link, screenshots.

## Be ready to explain it
Read the report's section 5 once. If a reviewer asks, you should be able to say what conversion rate is, why the pageview file is truncated, and why mobile converts lower.
