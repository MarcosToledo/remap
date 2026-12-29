/* Play screen of Remap Machine: colours and positions in one place. Change a number, save, and see it in Remap Studio.

   The screen has 800 x 480 pixels, with 0,0 at the top left. The touch area and the area that is drawn again follow
   these numbers. The keys are pictures: their colours are in design/screen.css. */

/* ---- Colours ---- */
#define INK      0x4A4438      /* Text and lines on the panel */
#define CREAM    0xF6EDD6      /* Text on the dark window */
#define DIM      0xA8A08B      /* Quiet text: BPM, UNSAVED */
#define ONLIT    0x1E1A12      /* Text on amber (on) */

/* ---- Positions ---- */
#define BPM_X    156           /* Where the BPM number starts */
#define BPM_Y    112           /* Middle of the BPM line */
#define NAME_X   400           /* Centre of the preset name */
#define NAME_Y   163
#define EDIT_X   552           /* Top left corner of the EDIT key */
#define EDIT_Y   94
#define FS_NAME_Y  398         /* Effect name on the footswitch */
#define FS_STATE_Y 447         /* ON and OFF */
