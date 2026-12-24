# Session, 24 March 2026

**14:02, me:** Some members got two rent reminders yesterday. Find out why and fix it. The next lot go out at 9 tomorrow morning so it can't wait long.

**14:09, agent:** The server's clock moved to summer time planning on the 22nd, so my first guess was that the job ran twice. The log shows one run yesterday, at 08:00:03, so it isn't that.

**14:20, agent:** Found it. The treasurer uploaded her sheet twice, on 2 March and 19 March. Each upload adds a new row for every plot, and `toSend` sends all of them. 18 plots have two rows.

**14:22, me:** Right. If there are two, use the newer one. She uploaded it again because some addresses were wrong. Sabine Okonjo on plot 31 (sabine.okonjo@example.org, 07700 900233) rang me about hers.

**14:31, agent:** I tried a unique index on plot and due date so it can't happen again. It fails on the live copy, because the 18 pairs are already there: `could not create unique index, key (plot, due)=(31, 2026-03-30) is duplicated`. I've taken the migration out again. The old rows would have to go first.

**14:33, me:** Don't delete anything from the live table. The committee wants to see what was sent. We can talk about an index another time.

**14:40, agent:** Understood. I'll choose the newest row when sending instead. Should the import stop adding second rows too?

**14:41, me:** Leave `src/import.ts` alone, Femi's halfway through rewriting it. I'll tell him.

**14:58, agent:** `toSend` now keeps the newest row for each plot. All tests pass, and I've committed it on `one-reminder`.

**15:05, me:** Here's the mail login if you want to try a real one, only ever to my own address: `smtp://reminders:Tulip-77-kite@mail.example.org`. By the way I was wrong earlier, they go at 8 not 9.

**15:16, agent:** Sent one test to you. It arrived.

**15:24, agent:** One more case. The mail server refused a few of the second copies yesterday, so those still count as unsent. Their members already had the first copy, and would get another email tomorrow. I've added a test for it and I'm changing `toSend` now.

**15:26, me:** Good spot. I have to go. Don't put it live without Nia looking at it, she's around from 7.
