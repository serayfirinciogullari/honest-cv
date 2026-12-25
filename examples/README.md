# Example (everyone and everything here is invented)

Defne Örnek, the companies and the job posting don't exist. Claude wrote these files by following the skill, with made-up answers from a made-up candidate.

- `base_cv.md`, `verified_skills.md`: the candidate's facts
- `applications/northpine/posting.md`: the job
- `applications/northpine/gap_report.md`: what fits, what was asked, what's missing
- `applications/northpine/project_ideas.md`: what to build to close the gaps
- `applications/northpine/cv.md`: the tailored CV, and the same CV as `.pdf`, `.docx` and `.tex` (for Overleaf)
- `applications/northpine/cv_with_inventions.md`: the same CV with false claims added on purpose, to show what `check_claims.py` catches

Try it from this folder:

```
python ../plugins/honest-cv/skills/honest-cv/scripts/check_claims.py --cv applications/northpine/cv_with_inventions.md --facts base_cv.md --facts verified_skills.md --posting applications/northpine/posting.md
```
