# Architecture: Item Reviewer

Optional technical notes. The target platform is the one this blueprint names; it never locks anyone in. The model is a suggestion.

- **Target platform:** Not chosen yet.
- **Model:** Claude Sonnet 5.5, as a suggestion.
- **Stops for a person:** Before it drafts a replacement item, and before it saves or sends the report anywhere outside the conversation.

## Notes

It works in one conversation and keeps nothing between conversations.

It needs no connector. The person gives it the items, the blueprint and the source material as files or pasted text.

Item statistics need a place to run Python 3.9 or later, for the script in the Item analysis brief skill. Without one, it reviews the form by reading and says the statistics were left out.

It was tested on Claude Sonnet 5.5. Any capable model can be tried against the rubric.
