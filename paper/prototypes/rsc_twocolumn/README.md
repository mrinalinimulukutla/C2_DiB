# Two-column manuscript preview

Both layouts use the same manuscript text and typography in
`paper/data_in_brief.tex`. Edit that file for all content changes.

Select the main document in Overleaf:

- One column: `paper/data_in_brief.tex`.
- Two columns: `paper/data_in_brief_rsc_twocolumn_prototype.tex`.

The two-column entry point sets a layout switch and inputs the shared manuscript.
The historical prototype filename is retained for existing links. Both versions use
Charter serif body text and sans-serif titles, headings, paragraph headings and
captions, so only the column layout differs. Large
figures span both columns; the specifications and column-definition tables use
full-width pages. Both versions use justified captions and centered page numbers.

Outputs:

- `../../rendered/data_in_brief.pdf`: one-column manuscript.
- `data_in_brief_rsc_twocolumn_prototype.pdf`: two-column manuscript.
- `title_page.png`, `two_column_body.png`, `figure4_page.png`: preview images.

## Editorial reconciliation

The shared source combines edits from both histories:

- `7fa6ae8`: updated author order (Ali Rachidi after Brent Vela).
- `35e910a`: confirmed SFE units, removed the resolved BAA simulation note,
  and retained the reminder to add Kacper to the author list.
- `4548d32`: revised processing-comparison wording and AI disclosure.
- `65ac8d8`: latest explanation of the additional BBA17–BBA19 records.
- `b15bc34`: revised coverage wording and related-article citation placement.
- `1a3f223`: clarified that processing flag 0 means unsuccessful cold rolling.
- Current review: shorter Figure 2 caption, counts relocated to Coverage,
  justified captions, and restored centered page numbers.

The correspondence line uses the main manuscript's explicit “Email” wording.
