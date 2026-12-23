/* Exposure, gain and brightness, from the FPGA's two light meters. Everything goes by one number for each eye: the light of the scene, as
 * electrons that four pixels of the camera together would collect in the longest exposure of one picture. */
#ifndef LIGHT_H
#define LIGHT_H

#include <stdbool.h>
#include <stdint.h>

void light_start(bool night);                           /* the cameras begin anew in this mode: what follows is for them */
void light_first(unsigned cameras);                     /* sends them the exposure for their first picture */
void light_cameras(unsigned cameras);                   /* these ones send pictures now: bits 0 and 1 */
void light_picture(uint32_t picture, bool sends);       /* on the interrupt before this picture: what belongs to it. Do the cameras send it? */
void light_meter(uint32_t picture, const uint32_t meter[2]);    /* what this picture showed. It is over, and the next one has just begun */
void light_pulsed(bool pulsed);                         /* the infrared lights flash 25 times a picture: an exposure must be a whole number of them */
bool light_is_night(void);
bool light_should_change(void);                         /* from day to night or back: the cameras have to be set up anew */
float light_scene(void);                                /* electrons, of the eye that sees more */

#endif
