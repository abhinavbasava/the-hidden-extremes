# Email to the chapter advisor (draft, v13; question 4 narrowed in v16 after checking the guide)

Send from Abhinav's school account, copy Pratyush. Edit freely; it should
sound like you. ChatGPT's v12 audit (release gate 4) asked for this now
because five answers could change the design.

---

**Subject:** Data Science and Analytics: five rule questions before we freeze our dataset

Hi [advisor name],

Pratyush and I are entering Data Science and Analytics this year. Our project
asks a generative AI model to estimate EPA site-day PM2.5 summaries during
wildfire smoke, then compares its answers with the withheld reference values. Before we lock our design on December 15, could you help us
confirm five things, or forward this to the state event coordinator?

1. **Structured dataset and reference-data delivery.** The theme requires the
   AI-generated dataset in a structured format (CSV/XLSX/JSON), while the
   preconference instructions list PDF uploads. Where should the actual CSV
   and exact prompts be submitted: as a link in the portfolio, separately, or
   through another approved method? Our AI-generated dataset is scored against
   real EPA readings in a separate answer key that the AI never sees. Is a
   separate real-data file allowed, and should we submit it?
2. **One dataset with repeated rows.** We ask the AI the same question three
   times under five information conditions, so each site-day appears 15
   times in one CSV file. Does that count as one consolidated dataset? We
   will also provide a summary file with one row per site-day (at least 500
   distinct site-days). Does the guide's 500-row requirement count distinct
   site-days, and does it apply to the AI-generated file, the EPA source data,
   or both?
3. **Deadlines.** What are the exact upload deadlines, event dates and time zones for the
   Eastern Regional, North Carolina State, and TSA Nationals? We have seen
   February 12 at ECU and April 15-17 for state, but want to verify these
   against the current official schedule.
4. **Semifinal.** The guide says one laptop, AI tools allowed, no internet or
   electricity provided, and a hotspot allowed. May we bring prepared code,
   templates or notes, and how do we submit our work there? Are there any
   restrictions on prewritten generic templates versus prebuilt project work?
5. **State approval and forms.** The event listing has an approval marker.
   Does our state advisor need to approve the entry before we proceed? Could
   you share the 2027-2028 Forms Appendix and the current General Rules on
   Generative AI so our Resources and AI Reflection is complete?

Thank you,
Abhinav Basava and Pratyush
Panther Creek High School TSA

---

Log the answer, with its date and sender, in `PROJECT_STATUS.md` under the
calendar. If the coordinator says a separate reference file is not allowed,
stop and tell the team before the freeze: the scoring design depends on it.
