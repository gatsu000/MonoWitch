.pragma library
// SPDX-FileCopyrightText: 2026 Mono Witch contributors
// SPDX-License-Identifier: GPL-3.0-or-later
// Mono Witch glass tokens, shared by every desktop card
var ink = "#ffffff";
var dim = "#c4ffffff";    // white at 0.77
var faint = "#80ffffff";  // white at 0.5
var edge = "#38ffffff";   // inner hairlines, inactive ticks, empty progress
var pill = "#1fffffff";   // agenda rows, chips
var rim = "#4dffffff";    // card border
var tint = "#66000000";   // black at 0.4 over the blurred wallpaper
var solid = "#b0141414";  // face when no wallpaper is reachable
var warn = "#dcc872";
var crit = "#ff7070";
var radius = 22;
var nerd = Qt.fontFamilies().indexOf("DepartureMono Nerd Font") >= 0;
var font = nerd ? "DepartureMono Nerd Font" : "monospace";
// DepartureMono is drawn on an 11px grid: keep sizes on multiples of 11
var small = 11;
var mid = 22;
var huge = 66;

function tr(english, turkish) {
    return Qt.locale().name.indexOf("tr") === 0 ? turkish : english;
}

function pad2(n) {
    return n < 10 ? "0" + n : "" + n;
}
