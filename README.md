# honest-cv

**Tailor your CV to a job posting without letting the AI make things up. You get an ATS-friendly Word or PDF file.**

Ask an AI to adapt your CV and it will happily give you a tool you've never used or a "40% improvement" nobody measured. This Claude Code plugin works from your real CV, asks you about the gaps instead of filling them in, and then runs a script that flags every number, skill, name and link that isn't in your own files.

[Türkçe README](README.tr.md)

![Left: the checker flags five invented claims in a CV. Right: the finished one-page CV.](docs/demo.png)

<sub>Left: real output of `check_claims.py` on a CV with five false claims added on purpose. Right: the finished PDF. The candidate, the companies and the posting are invented; every file is in [`examples`](examples).</sub>

## What you get

For each job, a folder with:

- **A gap report** before anything is rewritten: what you already have and where, what might be true (it asks), and what you don't have.
- **Project ideas that would make you stand out**: two or three things to build that close those gaps, similar to the company's own work and starting from what you've already made. Each comes with the smallest version worth showing and a first step for today. They stay off your CV until you've built them. ([example](examples/applications/northpine/project_ideas.md))
- **A tailored CV**: the most relevant work first, in the language of the posting, on one page. Your original is never edited.
- **A claims check**: a list of anything in the new CV that your files don't back up. Claims that came from the posting are marked, because the wording may have been copied rather than true.
- **A finished, ATS-friendly file**: it asks "Word or PDF?" and gives you that. One column, standard section headings, real text that can be selected and read in order, no tables, images or icons, so applicant tracking systems (the software companies use to read CVs) can parse it. If your computer can't make a PDF, it says why and walks you through doing it on Overleaf.

It remembers your answers. Say you've used Docker, and where, and it's saved with that evidence. Say you've never used Kubernetes, and it won't ask again, and the check stops Kubernetes from appearing on any later CV.

## Install

In Claude Code:

```
/plugin marketplace add serayfirinciogullari/honest-cv
/plugin install honest-cv@honest-cv
```

Needs Python 3 (standard library only). Word files need nothing else. PDF files use the Chrome, Edge or Chromium you already have. Checking a PDF needs `pdftotext`.

## Use

Open a folder in Claude Code, paste a job posting, and say:

> tailor my CV to this job

> what project should I build to stand out for this job?

The first time, it asks for your current CV (PDF, Word, LaTeX or text) and builds your facts files from it.

You can also run the check on its own, on a CV written by any tool:

```
python check_claims.py --cv tailored.docx --facts my_real_cv.pdf --posting job.txt
```

## ATS-friendly, not ATS-guaranteed

The layout is built to be easy for these systems to read, and the CV uses the posting's own terms where they're true for you. But every company's system and settings are different, so no tool can promise you'll pass one. This one won't add keywords you can't back up, and it won't hide text in the file.

## What the check can't do

It compares words, not meaning. It won't notice that "helped with" became "led", that a real tool is listed under the wrong job, or that a number written as a word is wrong. If the CV is in a different language from your files, translated words get flagged too. So read every line before you send it: you're the one who has to talk about it in the interview.

## Your data

Your CV and answers stay in files on your computer, in the folder you choose. Claude reads them to do the work, so they are sent to Anthropic like anything else in a Claude Code session. If the folder is a git repository, the plugin warns you before saving personal data there.

## Why I built this

The idea came from a CV prompt I saw on social media. I used it on a real application, kept fixing what went wrong, and ended up with different rules: original CVs are read-only, every skill needs evidence, "no" is remembered. The check came last, because telling an AI not to invent things isn't the same as checking that it didn't.

## License

MIT

---

Built by **Seray Fırıncıoğulları**, full-stack developer building AI-powered products.
[LinkedIn](https://www.linkedin.com/in/seray-firinciogullari/) · serayfrncol@gmail.com · [More projects](https://github.com/serayfirinciogullari)
