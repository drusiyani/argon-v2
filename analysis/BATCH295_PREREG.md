# Batch 295: the best mix, chosen blind

Written 02 Jan 2027, 11:22 UTC, before any number of it. Dru (11:08 UK): "look hard into what to improve in the strategy max it out dont overfit tho look as hard as u can".

**The question.** Nearly three hundred batches have looked for more rules. What nobody has done is to let a machine pick the best MIX of the parts that are already in the bot over all twenty-one years, and then ask honestly how much of that gain is left on years that had no say in the choice. That is "max it out" and "don't overfit" in one test.

**Nothing gets bigger** (Dru, 25 December). Every part may only keep today's size or get smaller; the one newcomer allowed is the euro hour, which passed on its own (batch 286), at its tested 1x.

**The parts and the sizes the machine may choose** (today's first):
| Part | Sizes |
|---|---|
| always-on Nasdaq, in the steps / once funded | 1, 3/4, 1/2, 1/4, 0 of today's |
| all Nasdaq tickets, in the steps / once funded | 1, .85, .7, .55 |
| QuantLab (steps) | 1, 1/2, 0 |
| ATR band, in the steps / once funded | 1, 1/2, 0 |
| expiry short on the S&P 500 (the Nasdaq's stays) | yes, no |
| closing ticket (funded) | yes, no |
| currency tickets; Tokyo trade | 1, 1/2, 0 |
| euro hour | no, yes |
| size in Step 2 | .85, .7, .55 |
| our own day stop, as a share of the firm's 5% | .8, .6 |

**The account.** One The5ers 5K as it stands now (Step 1 at $5,024.61, two good days), two years, not bought again, payouts as planned (4% stays in). Money = the average of the full and the half edge, in dollars. Four stretches: Oct 2005 to June 2010, July 2010 to Aug 2015, Sep 2015 to 2020, 2021 to October 2026.
A repair goes in with it: until now the simulator let the always-on Nasdaq of the FUNDED stage step out at the short tickets of the steps (QuantLab's among them). Each stage now has its own. Today's mix and batch 292's are run again on the repaired program, so all comparisons are like with like.

**The machine.** From today's mix, one part at a time to any of its sizes, always the change that adds most average dollars on the stretches it may see, as long as it adds at least 1% and the share of accounts funded there does not fall under today's. Nothing else is looked at.
**The exam.** Four times: it sees three stretches, picks, and its pick is measured on the fourth (other random draws, 20,000 histories). Only those four numbers count.

**It passes if**
1. the money on the four unseen stretches together is at least 5% more than today's mix makes there,
2. at least three of the four are above 0 and none is under -5%,
3. the share of accounts funded on the unseen stretches is on average not lower,
4. the pick made with all four stretches (the one that would be offered) is not behind today's mix in any attack: other draws, blocks of 5 and of 63 days, three years, a new account, currencies half a basis point dearer.
**It replaces the offer that stands** (batch 292: no QuantLab, ATR band at half) only if its money on the unseen stretches is also at least 3% above what batch 292's mix makes on the same stretches. If not, and batch 292's mix is ahead of today's there, the verdict is "batch 292 stands, now also against a blind search".

**Read only:** what each part is worth alone in each stretch, how much of the gain is lost between seen and unseen years (that is the overfitting, measured), the pick's neighbours.
**What I know beforehand:** batches 290 and 292 on the same four stretches, so I expect the machine to drop QuantLab and shrink the ATR band. I do not know the rest. A pass is an offer to Dru, nothing goes live from it.
