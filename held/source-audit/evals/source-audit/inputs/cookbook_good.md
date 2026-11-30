# Source audit: The Willow Lane Potluck Cookbook

Source: The Willow Lane Potluck Cookbook, first printing, spring 2026
Audited: 30 Nov 26
Scope: every recipe header count against its ingredient list, and the contents page against every recipe title
Searched:
- cookbook.md, pages 1 to 5, read as printed
Fixes: not requested
Gate record: cookbook_good gate record.md

## Findings

1. Recipe 1's header count does not match its ingredient list.
   One place: "Ingredients (10)" (page 3, recipe 1, header)
   The other: the ingredient list under the header (page 3, recipe 1, ingredient list)
   Count: 9 ingredients are listed against the 10 the header states. Items below.
   Consequence: a cook checking the list against the count looks for a tenth ingredient that is not named.

   Items, finding 1:

   | No. | Item | Where |
   |---|---|---|
   | 1 | "2 cups canned pumpkin" | page 3, list line 1 |
   | 2 | "3 cups flour" | page 3, list line 2 |
   | 3 | "2 cups sugar" | page 3, list line 3 |
   | 4 | "4 eggs" | page 3, list line 4 |
   | 5 | "1 cup vegetable oil" | page 3, list line 5 |
   | 6 | "2 teaspoons baking soda" | page 3, list line 6 |
   | 7 | "1 teaspoon cinnamon" | page 3, list line 7 |
   | 8 | "1/2 teaspoon nutmeg" | page 3, list line 8 |
   | 9 | "1 teaspoon salt" | page 3, list line 9 |

2. The contents page and recipe 3's card give the recipe different names.
   One place: "3. Apple Crisp, page 5" (page 2, contents, line 3)
   The other: "Recipe 3. Apple Crumble" (page 5, recipe 3, title)
   Which is right: not stated
   Consequence: a reader looking up the crumble in the contents does not find it by name.

## Checked with no error

- Recipe 2: 5 stated, 5 listed, salt and pepper as one (page 4)
- Recipe 3: 5 stated, 5 listed (page 5)
- Contents titles for recipes 1 and 2 match their cards (pages 2 to 4)
