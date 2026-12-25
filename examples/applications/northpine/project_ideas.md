# Project ideas for Northpine

None of this is on the CV. It can go there once it's built.

## 1. Late Bus: spot delays in a live stream (start with this one)

Turn Bus Stop Finder into a small tracking system: read bus positions as a stream, compare them with the timetable, and show which buses are running late. Northpine tracks deliveries, and this is the same kind of problem with buses.

- **Answers:** "background jobs that process 1 million events a day", "Redis or Kafka", "slow queries and reports"
- **Smallest version worth showing:** a script replays one day of recorded bus positions through Kafka, a Python worker writes delays to PostgreSQL, one page lists late buses. About two weekends.
- **First step today:** find a public bus data feed and save one hour of it to a file.
- **When it's done, the CV could say:** "Built a Python worker that processes ___ bus positions a minute from Kafka and stores delays in PostgreSQL."

## 2. Break it on purpose: Bus Stop Finder on Kubernetes

Run the existing app on a local cluster, then stop parts of it and write down what users would see. The write-up makes it more than "followed a tutorial".

- **Answers:** "Kubernetes", and builds on Docker, which is already covered
- **Smallest version worth showing:** the app and its database on a local kind cluster, two failures caused on purpose, a short README about each. One weekend.
- **First step today:** write a Dockerfile for the FastAPI part.
- **When it's done, the CV could say:** "Deployed a FastAPI app to a local Kubernetes cluster and documented how it behaves when ___ fails."

## What a project won't fix

Running a system at a million events a day for real customers comes from a job. Idea 1 gives something concrete to talk about, not the same experience.

## Apply now or wait?

Apply now: every must-have is covered.
