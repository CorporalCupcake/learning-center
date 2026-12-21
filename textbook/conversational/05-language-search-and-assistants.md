# Can I bring my dog to Oak Street?

A buyer asks, “Can I bring my dog to Oak Street?” The brochure says “Pets welcome.” The lease says “Cats permitted. Dogs require written approval.” The buyer needs to know about that last sentence.

## How did we find the wrong answer?

Search for “dog” in the brochure and you’ll get nothing. Search the whole archive and you may find the dog policy for Pine Street. First narrow the search to Oak’s building and the lease in force today.

Now try “pets”, “dogs” and “animals”. Exact words help with names and apartment numbers. For wording that varies, turn each passage into a list of numbers chosen so that related passages tend to sit close together. That list is an **embedding**. Compare the question’s list with each passage’s list and keep the closest matches.

What if the first result says “Dogs are welcome” and the second says “Dogs are never welcome”? Both can be close to the question. Similarity helps locate the rule. You still have to read it.

## How does the assistant read the sentence?

Consider “Dogs require written approval. It must come from the owner.” What does “it” refer to? The meaning of “approval” matters more here than the word “dogs”.

A model breaks text into pieces, called **tokens**, and gives each a numerical representation. As it processes “it”, it can give earlier pieces different weights and mix the information they carry. That weighted lookup is **attention**. The weights come from comparing what this position seeks with what each available position offers.

To write a reply, the model scores possible next pieces. Say “written” scores 1,001 and “verbal” scores 1,000. Subtract 1,001 from both. The difference stays one, and exponentiating 0 and −1 is easy. Divide each result by their sum. With just these choices, “written” gets about 73%. This conversion is **softmax**. The number describes a choice of words. The lease supplies the evidence.

## Where should the answer come from?

Give the model the current lease paragraph with its section number. Ask it to answer using that paragraph and point to the clause. Looking up evidence before composing a reply is **retrieval-augmented generation**.

A useful reply would be “You’ll need written approval from the owner before bringing a dog. See section 4 of the lease.” If the page ends after “Dogs require”, fetch the next page. If it’s missing, say what still needs checking.

Test the two steps independently. Was section 4 among the passages returned? With section 4 supplied directly, did the answer keep the approval condition? Those two questions tell you where to spend the next hour.

## What if the buyer says yes?

“Yes” might mean “I understand.” Before reserving a viewing, show Oak’s address and the time and get a clear request to book. The calendar service checks permissions and availability.

Suppose the confirmation takes so long that the buyer taps twice. Give both attempts the same booking reference and have the service return the existing reservation on a repeat. We’ll use that same trick when a listing arrives twice.
