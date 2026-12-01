# Email to the chapter advisor (draft, v13; question 4 narrowed in v16 after checking the guide)

Send from Abhinav's school account, copy Pratyush. Edit freely; it should
sound like you. ChatGPT's v12 audit (release gate 4) asked for this now
because three answers could change the design.

---

**Subject:** Data Science and Analytics: four rule questions before we freeze our dataset

Hi [advisor name],

Pratyush and I are entering Data Science and Analytics this year. Our project
asks a generative AI model to estimate air-quality readings that EPA monitors
actually recorded during wildfire smoke, then compares its answers with the
real readings. Before we lock our design on December 15, could you help us
confirm four things, or forward this to the state event coordinator?

1. **Reference data.** Our AI-generated dataset is scored against real EPA
   readings kept in a separate answer key that the AI never sees. Is a
   separate real-data file allowed alongside the AI-generated dataset, and
   should we submit it?
2. **One dataset with repeated rows.** We ask the AI the same question three
   times under five information conditions, so each site-day appears 15
   times in one CSV file. Does that count as one consolidated dataset?
3. **Deadlines.** What are the exact upload deadline and time zone for the
   Eastern Regional (February 12 at ECU) and for state (April 15-17)?
4. **Semifinal.** The guide says one laptop, AI tools allowed, no internet or
   electricity provided, and a hotspot allowed. May we bring prepared code,
   templates or notes, and how do we submit our work there?

Thank you,
Abhinav Basava and Pratyush
Panther Creek High School TSA

---

Log the answer, with its date and sender, in `PROJECT_STATUS.md` under the
calendar. If the coordinator says a separate reference file is not allowed,
stop and tell the team before the freeze: the scoring design depends on it.
