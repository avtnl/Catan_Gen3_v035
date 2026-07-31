# -*- coding: utf-8 -*-
"""
Created on Sun Feb  4 23:15:52 2024

@author: avtnl
"""
import copy
import math
import random
import pygame

from objects.constants import WIN, LGRAY, LIST_OF_DCARDS, HUMAN_PLAYER, HP_ID, FNFREQ, FILENAME_Freq, FILENAME_MG, FILENAME_Log, VICTORY, NO_GUI_AT_ALL_TF, MG
from objects.constants import SOUND_PlayDcard, convert_color
from objects.player_v045 import Player
from objects.robber_v045 import remove_robber, strategy_regarding_robber
from objects.gui_game_v045 import update_scoreboard, displayTDinfo, hide_accept_and_reject, update_scoreboard
from objects.human_player_v045 import pressed_button_buy_road, validate_buttons_HP, set_robber_by_HP

#=========================================================================
def shuffle_dcards():

    if FNFREQ=="Y":
        f= open(FILENAME_Freq,"a")
        f.write("dcard_logic.py | shuffle_dcards"+"\n")
        f.close()

    list_of_dcards=copy.copy(LIST_OF_DCARDS)
    dcards_stack=[]
    while len(list_of_dcards)!=0:
        random_dcard=random.randint(1, len(list_of_dcards))-1
        dcards_stack.append(list_of_dcards[random_dcard])
        list_of_dcards.pop(random_dcard)
    print("dcards_stack: "+str(dcards_stack))
    return dcards_stack
#=========================================================================

#=========================================================================
def pick_dcard(mygame):

    if FNFREQ=="Y":
        f= open(FILENAME_Freq,"a")
        f.write(str(mygame.sequence_number)+" | "+str(mygame.state)+" | dcard_logic.py | pick_dcard"+"\n")
        f.close()

    if len(mygame.dcards_stack)>0:
        picked_dcard=mygame.dcards_stack[0]
        mygame.dcards_stack.pop(0)
        add_dcard(mygame, picked_dcard)
    else:
        picked_dcard=""
    return picked_dcard
#=========================================================================

#=========================================================================
def add_dcard(mygame, picked_dcard):

    if FNFREQ=="Y":
        f= open(FILENAME_Freq,"a")
        f.write(str(mygame.sequence_number)+" | "+str(mygame.state)+" | dcard_logic.py | add_dcard"+"\n")
        f.close()

    player=mygame.players[mygame.turn-1]
    player.number_of_dcards+=1
    mygame.turn_details.dcard_bought_in_turn_TF=True
    if picked_dcard=="victory_point":
        #mygame.turn_details.dcard_bought_in_turn[0]+=1
        for dcard in player.dcards:
            if dcard.type_dcard=="victory_point":
#                dcard.bought_this_turn+=1
                dcard.not_played+=1
                dcard.details_buy.append("R"+str(mygame.round)+"/T"+str(mygame.turn))
                player.dcard_summary[0][2]+=1
                player.points+1

                for sd in mygame.strategy_dashboard:
                    if sd.player_id==player.id:
                        sd.victory_points+=1
                        sd.victory_points_dcard+=1

                validate_dcard(mygame)
                # vp=player.points
                # vp_dcard=player.dcard_summary[0][2]
                # if vp+vp_dcard>=VICTORY:
                #     process_dcard_vpoint(mygame, mygame.players[mygame.turn-1], vp_dcard)
                #     mygame.manager.game_over(mygame)
                
    elif picked_dcard=="knight":
        #mygame.turn_details.dcard_bought_in_turn[1]+=1
        for dcard in player.dcards:
            if dcard.type_dcard=="knight":
                dcard.bought_this_turn+=1
#                dcard.not_played+=1
                dcard.details_buy.append("R"+str(mygame.round)+"/T"+str(mygame.turn))
                player.dcard_summary[1][1]+=1
    elif picked_dcard=="two_free_roads":
        #mygame.turn_details.dcard_bought_in_turn[2]+=1
        for dcard in player.dcards:
            if dcard.type_dcard=="two_free_roads":
                dcard.bought_this_turn+=1
#                dcard.not_played+=1
                dcard.details_buy.append("R"+str(mygame.round)+"/T"+str(mygame.turn))
                player.dcard_summary[2][1]+=1
    elif picked_dcard=="year_of_plenty":
        #mygame.turn_details.dcard_bought_in_turn[3]+=1
        for dcard in player.dcards:
            if dcard.type_dcard=="year_of_plenty":
                dcard.bought_this_turn+=1
#                dcard.not_played+=1
                dcard.details_buy.append("R"+str(mygame.round)+"/T"+str(mygame.turn))
                player.dcard_summary[3][1]+=1
    elif picked_dcard=="monopoly":
        #mygame.turn_details.dcard_bought_in_turn[4]+=1
        for dcard in player.dcards:
            if dcard.type_dcard=="monopoly":
                dcard.bought_this_turn+=1
#                dcard.not_played+=1
                dcard.details_buy.append("R"+str(mygame.round)+"/T"+str(mygame.turn))
                player.dcard_summary[4][1]+=1
#=========================================================================

#=========================================================================
def validate_dcard(mygame):

    if FNFREQ=="Y":
        f= open(FILENAME_Freq,"a")
        f.write(str(mygame.sequence_number)+" | "+str(mygame.state)+" | dcard_logic.py | validate_dcard"+"\n")
        f.close()

    if mygame.players[mygame.turn-1].number_of_dcards>0:
        vp=mygame.players[mygame.turn-1].points
        vp_dcard=mygame.players[mygame.turn-1].dcard_summary[0][2]
        if vp+vp_dcard>=VICTORY:
            process_dcard_vpoint(mygame, mygame.players[mygame.turn-1], vp_dcard)
            mygame.manager.game_over(mygame)
#=========================================================================

#=========================================================================
def process_dcard_vpoint(mygame, player, input_vpoint):

    if FNFREQ=="Y":
        f= open(FILENAME_Freq,"a")
        f.write(str(mygame.sequence_number)+" | "+str(mygame.state)+" | dcard_logic.py | process_dcard_vpoint"+"\n")
        f.close()

    pygame.draw.rect(WIN, LGRAY, [880, 445, 296, 170])
#    mygame.players[HP_ID-1].points+=input_vpoint
#    mygame.players[HP_ID-1].dcard_summary[0][2]-=input_vpoint
#    mygame.players[HP_ID-1].dcard_summary[0][3]+=input_vpoint
    player.points+=input_vpoint
    player.dcard_summary[0][2]-=input_vpoint
    player.dcard_summary[0][3]+=input_vpoint
#    for dcard in mygame.players[HP_ID-1].dcards:
    for dcard in player.dcards:
        if dcard.type_dcard=="victory_points":
            dcard.not_played-=input_vpoint
            dcard.played+=input_vpoint
            dcard.details_played.append("R"+str(mygame.round)+"/T"+str(mygame.turn)+": "+str(input_vpoint)+" VP")
#    mygame.players[HP_ID-1].number_of_dcards-=input_vpoint
    player.number_of_dcards-=input_vpoint
    for sd in mygame.strategy_dashboard:
        if sd.player_id==player.id:
            sd.number_of_dcards-=input_vpoint
    update_scoreboard(mygame)
    displayTDinfo(mygame)
    message=[mygame.players[player.id-1].id, "played_dcard_victory_point, "+str(input_vpoint)+"vp in total"] ##### Ties to Tweet  
    mygame.gui.add_tweet(message)
    mygame.gui.update_twitter()
    if MG==True:
        f= open(FILENAME_MG,"a")
        f.write(" 152 - played_dcard_victory_point, "+str(input_vpoint)+"vp in total"+"\n")
        f.close()
    mygame.game_log([[1, "Played_DCard_Victory_Point"], [2, mygame.sequence_number], [3, mygame.round], [4, mygame.turn], [15, input_vpoint*-1], [18, player.id], [19, 5], [20, "Played_DCard"]])
    mygame.log_turn_data2(["Played_DCard_Victory_Point", input_vpoint])
    # add twitter
    # add log
#=========================================================================

#=========================================================================
def process_dcard_knight(mygame, player):
    
    def check_for_largest_army(knights_played_by_player):
        knights_played=[0,0,0,0,0] ##### Format: [dummy, P1, P2, P3, P4]
        largest_armyYN=["B","N","N","N","N"] ##### Format: [dummy, P1, P2, P3, P4]
        player.size_largest_army+=1
        for sd in mygame.strategy_dashboard:
            if sd.player_id==player.id:
                sd.largest_army=knights_played_by_player
                break
        knights_played[1]=mygame.players[0].size_largest_army
        largest_armyYN[1]=mygame.players[0].largest_armyYN
        knights_played[2]=mygame.players[1].size_largest_army
        largest_armyYN[2]=mygame.players[1].largest_armyYN
        knights_played[3]=mygame.players[2].size_largest_army
        largest_armyYN[3]=mygame.players[2].largest_armyYN
        knights_played[4]=mygame.players[3].size_largest_army
        largest_armyYN[4]=mygame.players[3].largest_armyYN
        max_knights=max(knights_played)
        if knights_played_by_player==max_knights and max_knights>=3:
            if largest_armyYN==["B","N","N","N","N"]:
                player.largest_armyYN="Y"
                mygame.players_impacted[mygame.turn-1]=True
                player.points+=2
                #player.size_largest_army=knights_played_by_player
                for sd in mygame.strategy_dashboard:
                    if sd.player_id==player.id:
                        sd.victory_points+=2
                        break
                mygame.game_log([
                    [1, "Largest_Army | Gained 2 VPoints"],
                    [2, mygame.sequence_number],
                    [3, mygame.round],
                    [4, mygame.turn],
                    [5, player.points],
                    [10, 2],
                    [13, player.size_largest_army],
                    [18, player.id],
                    [19, 4],
                    [20, "Largest_Army"],
                ])
                mygame.log_turn_data2(["Largest_Army", 0])
            elif player.largest_armyYN=="N":
                if largest_armyYN[1]=="Y":
                    if player.size_largest_army>knights_played[1]:
                        mygame.players[0].largest_armyYN="N"
                        mygame.players[0].points-=2
                        for sd in mygame.strategy_dashboard:
                            if sd.player_id==1:
                                sd.victory_points-=2
                                sd.largest_army=mygame.players[0].size_largest_army
                                break
                        mygame.game_log([
                            [1, "Largest_Army | Lost 2 VPoints"],
                            [2, mygame.sequence_number],
                            [3, mygame.round],
                            [4, mygame.turn],
                            [5, player.points],
                            [10, -2],
                            [13, player.size_largest_army],
                            [18, player.id],
                            [19, 4],
                            [20, "Largest_Army"],
                        ])
                        player.largest_armyYN="Y"
                        mygame.players_impacted[0]=True ##### player.id=1
                        player.points+=2
                        #player.size_largest_army=knights_played_by_player
                        for sd in mygame.strategy_dashboard:
                            if sd.player_id==player.id:
                                sd.victory_points+=2
                                sd.largest_army=knights_played_by_player
                                break
                        mygame.game_log([
                            [1, "Largest_Army | Gained 2 VPoints"],
                            [2, mygame.sequence_number],
                            [3, mygame.round],
                            [4, mygame.turn],
                            [5, player.points],
                            [10, 2],
                            [13, player.size_largest_army],
                            [18, player.id],
                            [19, 4],
                            [20, "Largest_Army"],
                        ])
                        mygame.log_turn_data2(["Largest_Army", 0])
                        mygame.log_turn_data2(["Largest_Army", 1])
                elif largest_armyYN[2]=="Y":
                    if player.size_largest_army>knights_played[2]:
                        mygame.players[1].largest_armyYN="N"
                        mygame.players[1].points-=2
                        for sd in mygame.strategy_dashboard:
                            if sd.player_id==2:
                                sd.victory_points+=2
                                sd.largest_army=mygame.players[1].size_largest_army
                                break
                        mygame.game_log([
                            [1, "Largest_Army | Lost 2 VPoints"],
                            [2, mygame.sequence_number],
                            [3, mygame.round],
                            [4, mygame.turn],
                            [5, player.points],
                            [10, -2],
                            [13, player.size_largest_army],
                            [18, player.id],
                            [19, 4],
                            [20, "Largest_Army"],
                        ])
                        player.largest_armyYN="Y"
                        mygame.players_impacted[1]=True ##### player.id=2
                        player.points+=2
                        #player.size_largest_army=knights_played_by_player
                        for sd in mygame.strategy_dashboard:
                            if sd.player_id==player.id:
                                sd.victory_points+=2
                                sd.largest_army=knights_played_by_player
                                break
                        mygame.game_log([
                            [1, "Largest_Army | Gained 2 VPoints"],
                            [2, mygame.sequence_number],
                            [3, mygame.round],
                            [4, mygame.turn],
                            [5, player.points],
                            [10, 2],
                            [13, player.size_largest_army],
                            [18, player.id],
                            [19, 4],
                            [20, "Largest_Army"],
                        ])
                        mygame.log_turn_data2(["Largest_Army", 0])
                        mygame.log_turn_data2(["Largest_Army", 2])
                elif largest_armyYN[3]=="Y":
                    if player.size_largest_army>knights_played[3]:
                        mygame.players[2].largest_armyYN="N"
                        mygame.players[2].points-=2
                        for sd in mygame.strategy_dashboard:
                            if sd.player_id==3:
                                sd.victory_points+=2
                                sd.largest_army=mygame.players[2].size_largest_army
                                break
                        mygame.game_log([
                            [1, "Largest_Army | Lost 2 VPoints"],
                            [2, mygame.sequence_number],
                            [3, mygame.round],
                            [4, mygame.turn],
                            [5, player.points],
                            [10, -2],
                            [13, player.size_largest_army],
                            [18, player.id],
                            [19, 4],
                            [20, "Largest_Army"],
                        ])
                        player.largest_armyYN="Y"
                        mygame.players_impacted[2]=True ##### player.id=3
                        player.points+=2
                        #player.size_largest_army=knights_played_by_player
                        for sd in mygame.strategy_dashboard:
                            if sd.player_id==player.id:
                                sd.victory_points+=2
                                sd.largest_army=knights_played_by_player
                                break
                        mygame.game_log([
                            [1, "Largest_Army | Gained 2 VPoints"],
                            [2, mygame.sequence_number],
                            [3, mygame.round],
                            [4, mygame.turn],
                            [5, player.points],
                            [10, 2],
                            [13, player.size_largest_army],
                            [18, player.id],
                            [19, 4],
                            [20, "Largest_Army"],
                        ])
                        mygame.log_turn_data2(["Largest_Army", 0])
                        mygame.log_turn_data2(["Largest_Army", 3])
                elif largest_armyYN[4]=="Y":
                    if player.size_largest_army>knights_played[4]:
                        mygame.players[3].largest_armyYN="N"
                        for sd in mygame.strategy_dashboard:
                            if sd.player_id==4:
                                sd.victory_points+=2
                                sd.largest_army=mygame.players[3].size_largest_army
                                break
                        mygame.players[3].points-=2
                        mygame.game_log([
                            [1, "Largest_Army | Lost 2 VPoints"],
                            [2, mygame.sequence_number],
                            [3, mygame.round],
                            [4, mygame.turn],
                            [5, player.points],
                            [10, -2],
                            [13, player.size_largest_army],
                            [18, player.id],
                            [19, 4],
                            [20, "Largest_Army"],
                        ])
                        player.largest_armyYN="Y"
                        mygame.players_impacted[3]=True ##### player.id=4
                        player.points+=2
                        player.size_largest_army=knights_played_by_player
                        for sd in mygame.strategy_dashboard:
                            if sd.player_id==player.id:
                                sd.victory_points+=2
                                sd.largest_army=knights_played_by_player
                                break
                        mygame.game_log([
                            [1, "Largest_Army | Gained 2 VPoints"],
                            [2, mygame.sequence_number],
                            [3, mygame.round],
                            [4, mygame.turn],
                            [5, player.points],
                            [10, 2],
                            [13, player.size_largest_army],
                            [18, player.id],
                            [19, 4],
                            [20, "Largest_Army"],
                        ])
                        mygame.log_turn_data2(["Largest_Army", 0])
                        mygame.log_turn_data2(["Largest_Army", 4])
        update_scoreboard(mygame)
        mygame.turn_details.dcard_played_in_turn_TF=True
        mygame.turn_details.dcard_played_in_turn[1]+=1
        validate_dcard(mygame)
        # if player.points<10 and player.points+player.dcard_summary[0][2]>=VICTORY:
        #     process_dcard_vpoint(mygame, player, player.dcard_summary[0][2])
        #     player.game.manager.game_over(mygame)
        #     # self.phase="Game Over"
        #     # display_gameover(self)
        #     # self.save_dice_rolls()  

    if FNFREQ=="Y":
        f= open(FILENAME_Freq,"a")
        f.write(str(mygame.sequence_number)+" | "+str(mygame.state)+" | dcard_logic.py | process_dcard_knight"+"\n")
        f.close()

    if NO_GUI_AT_ALL_TF==False:
        pygame.mixer.Sound.play(SOUND_PlayDcard)
        pygame.draw.rect(WIN, LGRAY, [880, 445, 296, 170])
#    mygame.players[HP_ID-1].dcard_summary[1][2]-=1 ##### Not Played
#    mygame.players[HP_ID-1].dcard_summary[1][3]+=1 ##### Played
    player.dcard_summary[1][2]-=1 ##### Not Played
    player.dcard_summary[1][3]+=1 ##### Played
#    for dcard in mygame.players[HP_ID-1].dcards:
    for dcard in player.dcards:
        if dcard.type_dcard=="knight":
            dcard.not_played-=1
            dcard.played+=1
            dcard.details_played.append("R"+str(mygame.round)+"/T"+str(mygame.turn))
            break
#    mygame.players[HP_ID-1].number_of_dcards-=1
    player.number_of_dcards-=1
#    player_sequence=mygame.players[player.id-1].sequence
#    for sd in mygame.strategy_dashboard:
#        if sd.player_id==player.id:
#            sd.number_of_dcards-=1
    if player.id in HP_ID:
        hide_accept_and_reject(mygame)
        mygame.gui.set_mode_duo("DCard_Show", "Show_available_tiles_for_steal", "DCard_Logic-329") 
    if NO_GUI_AT_ALL_TF==False:
        message=[mygame.players[player.id-1].id, "Played_Dcard_Knight"] ##### Ties to Tweet  
        mygame.gui.add_tweet(message)
        mygame.gui.update_twitter()
    if MG==True:
        f= open(FILENAME_MG,"a")
        f.write(" 372 - Played_Dcard_Knight"+"\n")
        f.close()
    f= open(FILENAME_Log,"a")
    f.write(" 375 - Played_Dcard_Knight"+"\n")
    f.close()
    mygame.game_log([[1,"Played_DCard_Knight"], [2, mygame.sequence_number], [3, mygame.round], [4, mygame.turn], [15, -1], [18, player.id], [19, 5], [20, "Played_DCard"]])
    mygame.log_turn_data2(["Played_DCard_Knight"])
#    check_for_largest_army(mygame.players[HP_ID-1].dcard_summary[1][2]) ##### Knights played by HP
    check_for_largest_army(player.dcard_summary[1][3]) ##### Knights played by Player
    remove_robber(mygame)
    if HUMAN_PLAYER==True:
        if player.id in HP_ID:
            mygame.gui.update_board(mygame.board, "")
            update_scoreboard(mygame)
            displayTDinfo(mygame)
            set_robber_by_HP(mygame)
        else:
            result_steal=strategy_regarding_robber(mygame)
            mygame.turn_details.validate_function_set_robber_by_HP=False
            if NO_GUI_AT_ALL_TF==False:
                mygame.gui.update_board(mygame.board, "")
                update_scoreboard(mygame)
                displayTDinfo(mygame)
            if MG==True:
                f= open(FILENAME_MG,"a")
                f.write(" 394 - Played_DCard_Knight | opponent_id: "+str(result_steal[0])+" | new tile for Robber: "+str(result_steal[1])+" | TW_id: "+str(result_steal[2])+"\n")
                f.close()
    else: ##### HUMAN_PLAYER==False
        result_steal=strategy_regarding_robber(mygame)
#        mygame.turn_details.validate_function_set_robber_by_HP=False
        if NO_GUI_AT_ALL_TF==False:
            mygame.gui.update_board(mygame.board, "")
            update_scoreboard(mygame)
            displayTDinfo(mygame)
        if MG==True:
            f= open(FILENAME_MG,"a")
            f.write(" 366 - Played_DCard_Knight | opponent_id: "+str(result_steal[0])+" | new tile for Robber: "+str(result_steal[1])+" | TW_id: "+str(result_steal[2])+"\n")
            f.close()
#=========================================================================

#=========================================================================
def process_dcard_two_free_roads_HP_1(mygame, player):

    if FNFREQ=="Y":
        f= open(FILENAME_Freq,"a")
        f.write(str(mygame.sequence_number)+" | "+str(mygame.state)+" | dcard_logic.py | process_dcard_two_free_roads_HP_1"+"\n")
        f.close()

    pygame.mixer.Sound.play(SOUND_PlayDcard)
    mygame.gui.set_mode("DCard_Show", False, "DCard_Logic-173")
    pygame.draw.rect(WIN, LGRAY, [880, 445, 296, 170])
#    player_color=mygame.players[HP_ID-1].color
#    player_sequence=mygame.players[HP_ID-1].sequence
    player_color=player.color
    player_sequence=player.sequence
    pressed_button_buy_road(mygame, player_color)
    hide_accept_and_reject(mygame)
#    message=[mygame.players[HP_ID-1].id, "Played_Dcard_Two_free_roads_#1"] ##### Ties to Tweet  
    message=[player.id, "Played_DCard_Two_Free_Roads_#1"] ##### Ties to Tweet  
    mygame.gui.add_tweet(message)
    mygame.gui.update_twitter()
    mygame.turn_details.dcard_played_in_turn_TF=True
    mygame.turn_details.dcard_played_in_turn[2]+=1
    if MG==True:
        f= open(FILENAME_MG,"a")
        f.write(" 431 - Played_DCard_Two_Free_Roads_#1"+"\n")
        f.close()
    f= open(FILENAME_Log,"a")
    f.write(" 434 - Played_DCard_Two_Free_Roads_#1"+"\n")
    f.close()
    mygame.game_log([[1,"Played_DCard_Two_Free_Roads_#1"], [2, mygame.sequence_number], [3, mygame.round], [4, mygame.turn], [15, -1], [18, player.id], [19, 5], [20, "Played_DCard"]])
    mygame.log_turn_data2(["Played_DCard_Two_Free_Roads_#1"])
#=========================================================================

#=========================================================================
def process_dcard_two_free_roads_HP_2(mygame, player):

    if FNFREQ=="Y":
        f= open(FILENAME_Freq,"a")
        f.write(str(mygame.sequence_number)+" | "+str(mygame.state)+" | dcard_logic.py | process_dcard_two_free_roads_HP_2"+"\n")
        f.close()

    mygame.gui.display_fresh_board(mygame.board, "Y")
    mygame.gui.update_board(mygame.board, "")
    update_scoreboard(mygame)
    displayTDinfo(mygame)
    mygame.players[player.id-1].dcard_summary[2][2]-=1
    mygame.players[player.id-1].dcard_summary[2][3]+=1
    player_color=mygame.players[player.id-1].color
    player_sequence=mygame.players[player.id-1].sequence

    pressed_button_buy_road(mygame, player_color)

    mygame.players[player.id-1].number_of_dcards-=1
    for dcard in mygame.players[player.id-1].dcards:
        if dcard.type_dcard=="two_free_roads":
            dcard.not_played-=1
            dcard.played+=1
            dcard.details_played.append("R"+str(mygame.round)+"/T"+str(mygame.turn))
    for sd in mygame.strategy_dashboard:
        if sd.player_id==player.id:
            sd.number_of_dcards-=1
    mygame.turn_details.dcard_played_in_turn_TF=True
    mygame.turn_details.dcard_played_in_turn[2]+=1            
    #hide_accept_and_reject(mygame)
    message=[mygame.players[player.id-1].id, "Played_DCard_Two_Free_Roads_#2"] ##### Ties to Tweet  
    mygame.gui.add_tweet(message)
    mygame.gui.update_twitter()
    if MG==True:
        f= open(FILENAME_MG,"a")
        f.write(" 472 - Played_DCard_Two_Free_Roads_#2"+"\n")
        f.close()
    f= open(FILENAME_Log,"a")
    f.write(" 475 - Played_DCard_Two_Free_Roads_#2"+"\n")
    f.close()
    mygame.game_log([[1,"Played_DCard_Two_Free_Roads_#2"], [2, mygame.sequence_number], [3, mygame.round], [4, mygame.turn], [18, player.id], [19, 5], [20, "Played_DCard"]])
    mygame.log_turn_data2(["Played_DCard_Two_Free_Roads_#2"])
#=========================================================================

#=========================================================================
def process_dcard_two_free_roads_AI(mygame, player):

    if FNFREQ=="Y":
        f= open(FILENAME_Freq,"a")
        f.write(str(mygame.sequence_number)+" | "+str(mygame.state)+" | dcard_logic.py | process_dcard_two_free_roads2"+"\n")
        f.close()

    for rcard in player.rcards:
        RCg=rcard.grain
        RCo=rcard.ore
        RCl=rcard.wood
        RCb=rcard.brick
        RCw=rcard.wool
    print(" 530 - dcard_logic.py | process_dcard_two_free_roads_AI (after) | Player: "+str(player.color)+"| rcards_in_hand: ["+str(RCg)+","+str(RCo)+","+str(RCl)+","+str(RCb)+","+str(RCw)+"]")
    if MG==True:
        f= open(FILENAME_MG,"a")
        f.write(" 532 - dcard_logic.py | process_dcard_two_free_roads_AI (after) | Player: "+str(player.color)+" rcards_in_hand: ["+str(RCg)+","+str(RCo)+","+str(RCl)+","+str(RCb)+","+str(RCw)+"]"+"\n")
        f.close()

    if NO_GUI_AT_ALL_TF==False:
        mygame.gui.display_fresh_board(mygame.board, "Y")
        mygame.gui.update_board(mygame.board, "")
        update_scoreboard(mygame)
        displayTDinfo(mygame)
    mygame.players[player.id-1].dcard_summary[2][2]-=1
    mygame.players[player.id-1].dcard_summary[2][3]+=1
    player_color=mygame.players[player.id-1].color
    player_sequence=mygame.players[player.id-1].sequence
    mygame.turn_details.dcard_played_in_turn_TF=True
    mygame.turn_details.dcard_played_in_turn[2]+=1            

    for outlook in player.outlook:
        next_road1=outlook.next_road1
    if next_road1!=[]:
        gui_color=convert_color(0, 1, player.color)
        mygame.occupy_road(next_road1, "Road", gui_color, "two_free_roads_#1")

    if NO_GUI_AT_ALL_TF==False:
        pygame.mixer.Sound.play(SOUND_PlayDcard)
        mygame.gui.set_mode("DCard_Show", False, "DCard_Logic-463")
        pygame.draw.rect(WIN, LGRAY, [880, 445, 296, 170])
        player_color=player.color
        player_sequence=player.sequence
        message=[player.id, "Played_DCard_Two_Free_Roads_#1"] ##### Ties to Tweet  
        mygame.gui.add_tweet(message)
        mygame.gui.update_twitter()
    if MG==True:
        f= open(FILENAME_MG,"a")
        f.write(" 473 - Played_DCard_Two_Free_Roads_#1"+"\n")
        f.close()
    f= open(FILENAME_Log,"a")
    f.write(" 476 - Played_DCard_Two_Free_Roads_#1"+"\n")
    f.close()
    mygame.game_log([[1,"Played_DCard_Two_Free_Roads_#1"], [2, mygame.sequence_number], [3, mygame.round], [4, mygame.turn], [15, -1], [18, player.id], [19, 5], [20, "Played_DCard"]])
    mygame.log_turn_data2(["Played_DCard_Two_Free_Roads_#1"])

#    pressed_button_buy_road(mygame, player_color)

    for outlook in player.outlook:
        next_road1=outlook.next_road1
    if next_road1!=[]:
        gui_color=convert_color(0, 1, player.color)
        mygame.occupy_road(next_road1, "Road", gui_color, "two_free_roads_#2")

    mygame.players[player.id-1].number_of_dcards-=1
    for dcard in mygame.players[player.id-1].dcards:
        if dcard.type_dcard=="two_free_roads":
            dcard.not_played-=1
            dcard.played+=1
            dcard.details_played.append("R"+str(mygame.round)+"/T"+str(mygame.turn))
    for sd in mygame.strategy_dashboard:
        if sd.player_id==player.id:
            sd.number_of_dcards-=1
    mygame.turn_details.dcard_played_in_turn_TF=True
    mygame.turn_details.dcard_played_in_turn[2]+=1            
    #hide_accept_and_reject(mygame)
    message=[mygame.players[player.id-1].id, "Played_DCard_Two_Free_Roads_#2"] ##### Ties to Tweet  
    mygame.gui.add_tweet(message)
    mygame.gui.update_twitter()
    if MG==True:
        f= open(FILENAME_MG,"a")
        f.write(" 472 - Played_DCard_Two_Free_Roads_#2"+"\n")
        f.close()
    f= open(FILENAME_Log,"a")
    f.write(" 475 - Played_DCard_Two_Free_Roads_#2"+"\n")
    f.close()

    print(" 604 - dcard_logic.py | process_dcard_two_free_roads_AI (after) | Player: "+str(player.color)+"| rcards_in_hand: ["+str(RCg)+","+str(RCo)+","+str(RCl)+","+str(RCb)+","+str(RCw)+"]")
    if MG==True:
        f= open(FILENAME_MG,"a")
        f.write(" 606 - dcard_logic.py | process_dcard_two_free_roads_AI (after) | Player: "+str(player.color)+" rcards_in_hand: ["+str(RCg)+","+str(RCo)+","+str(RCl)+","+str(RCb)+","+str(RCw)+"]"+"\n")
        f.close()

    mygame.game_log([[1,"Played_DCard_Two_Free_Roads_#2"], [2, mygame.sequence_number], [3, mygame.round], [4, mygame.turn], [18, player.id], [19, 5], [20, "Played_DCard"]])
    mygame.log_turn_data2(["Played_DCard_Two_Free_Roads_#2"])
#=========================================================================

#=========================================================================
def process_dcard_year_of_plenty_HP(mygame, player): ##### input_yop has format [g,o,w,b,w]

    if FNFREQ=="Y":
        f= open(FILENAME_Freq,"a")
        f.write(str(mygame.sequence_number)+" | "+str(mygame.state)+" | dcard_logic.py | process_dcard_year_of_plenty_HP"+"\n")
        f.close()

    pygame.mixer.Sound.play(SOUND_PlayDcard)
    pygame.draw.rect(WIN, LGRAY, [880, 445, 296, 285])
#    mygame.players[HP_ID-1].dcard_summary[3][2]-=1
#    mygame.players[HP_ID-1].dcard_summary[3][3]+=1
    player.dcard_summary[3][2]-=1
    player.dcard_summary[3][3]+=1
    input_plenty=[0,0,0,0,0,0]
    for rc in range (0,6):
        input_plenty[rc]+=mygame.turn_details.tile_type_selected_1[rc]
        input_plenty[rc]+=mygame.turn_details.tile_type_selected_2[rc]
    for dcard in mygame.players[player.id-1].dcards:
        if dcard.type_dcard=="year_of_plenty":
            dcard.not_played-=1
            dcard.played+=1
            dcard.details_played.append("R"+str(mygame.round)+"/T"+str(mygame.turn))
#    mygame.players[HP_ID-1].turn_details_dcard=input_plenty
#    mygame.players[HP_ID-1].number_of_rcards+=2
#    mygame.players[HP_ID-1].number_of_dcards-=1
    player.turn_details_dcard=input_plenty
    player.number_of_rcards+=2
    player.number_of_dcards-=1
    for sd in mygame.strategy_dashboard:
        if sd.player_id==player.id:
            sd.number_of_dcards-=1
            sd.number_of_rcards+=2
    mygame.turn_details.dcard_played_in_turn_TF=True
    mygame.turn_details.dcard_played_in_turn[3]+=1            
#    player_sequence=mygame.players[HP_ID-1].sequence
    player_sequence=player.sequence
#    message=[mygame.players[HP_ID-1].id, "Played_Dcard_Year_of_Plenty"] ##### Ties to Tweet  
    message=[player.id, "Played_DCard_Year_of_Plenty"] ##### Ties to Tweet  
    mygame.gui.add_tweet(message)
    mygame.gui.update_twitter()
    if MG==True:
        f= open(FILENAME_MG,"a")
        f.write(" 522 - Played_DCard_Year_of_Plenty"+"\n")
        f.close()
    f= open(FILENAME_Log,"a")
    f.write(" 525 - Played_DCard_Year_of_Plenty"+"\n")
    f.close()
#    for rcard in mygame.players[HP_ID-1].rcards:
    for rcard in player.rcards:
        idx=-1
        for i in input_plenty:
            idx+=1
            if idx==0:
                rcard.grain+=input_plenty[0]
                RCg=rcard.grain
            if idx==1:
                rcard.ore+=input_plenty[1]
                RCo=rcard.ore
            if idx==2:
                rcard.wood+=input_plenty[2]
                RCl=rcard.wood
            if idx==3:
                rcard.brick+=input_plenty[3]
                RCb=rcard.brick
            if idx==4:
                rcard.wool+=input_plenty[4]
                RCw=rcard.wool
    for dash in mygame.resource_card_dashboard:
        for z in dash.rp_game_player_view:
            if z[0]!=player.id and z[1]==player.id:   
                z[3]+=input_plenty[0]
                z[4]+=input_plenty[1]
                z[5]+=input_plenty[2]
                z[6]+=input_plenty[3]
                z[7]+=input_plenty[4]
    #pygame.draw.rect(WIN, LGRAY, [880, 445, 296, 230])
    mygame.gui.set_mode_duo("DCard_Show", "Show_last_Turn", "DCard_Logic-284") 
    update_scoreboard(mygame)
    displayTDinfo(mygame)
    if HUMAN_PLAYER==True and player.id in HP_ID:
        validate_buttons_HP(mygame) 
    mygame.game_log([[1,"Played_DCard_Year_of_Plenty"], [2, mygame.sequence_number], [3, mygame.round], [4, mygame.turn], [14, 2], [15, -1], [18, player.id], [19,5], [20, "Played_DCard"], [21, str(RCg)], [22, str(RCo)], [23, str(RCl)], [24, str(RCb)], [25, str(RCw)]])
    mygame.log_turn_data2=(["Played_DCard_Year_of_Plenty", input_plenty])
#=========================================================================

#=========================================================================
def process_dcard_year_of_plenty_AI(mygame, player, input_plenty): ##### input_plenty has format [g,o,w,b,w]

    if FNFREQ=="Y":
        f= open(FILENAME_Freq,"a")
        f.write(str(mygame.sequence_number)+" | "+str(mygame.state)+" | dcard_logic.py | process_dcard_year_of_plenty_AI"+"\n")
        f.close()

    for rcard in player.rcards:
        RCg=rcard.grain
        RCo=rcard.ore
        RCl=rcard.wood
        RCb=rcard.brick
        RCw=rcard.wool
    print(" 687 - dcard_logic.py | process_dcard_year_of_plenty_AI (before) | Player: "+str(player.color)+"| rcards_in_hand: ["+str(RCg)+","+str(RCo)+","+str(RCl)+","+str(RCb)+","+str(RCw)+"]")
    if MG==True:
        f= open(FILENAME_MG,"a")
        f.write(" 689 - dcard_logic.py | process_dcard_year_of_plenty_AI (before) | Player: "+str(player.color)+" rcards_in_hand: ["+str(RCg)+","+str(RCo)+","+str(RCl)+","+str(RCb)+","+str(RCw)+"]"+"\n")
        f.close()

    if NO_GUI_AT_ALL_TF==False:
        pygame.mixer.Sound.play(SOUND_PlayDcard)
        pygame.draw.rect(WIN, LGRAY, [880, 445, 296, 285])
    player.dcard_summary[3][2]-=1
    player.dcard_summary[3][3]+=1
    for dcard in mygame.players[player.id-1].dcards:
        if dcard.type_dcard=="year_of_plenty":
            dcard.not_played-=1
            dcard.played+=1
            dcard.details_played.append("R"+str(mygame.round)+"/T"+str(mygame.turn))
            break
    player.number_of_rcards+=2
    player.number_of_dcards-=1
    for sd in mygame.strategy_dashboard:
        if sd.player_id==player.id:
            sd.number_of_dcards-=1
            sd.number_of_rcards+=2
            break
    mygame.turn_details.dcard_played_in_turn_TF=True
    mygame.turn_details.dcard_played_in_turn[3]+=1            
    player_sequence=player.sequence
    if NO_GUI_AT_ALL_TF==False:
        message=[player.id, "Played_DCard_Year_of_Plenty | "+str(input_plenty)] ##### Ties to Tweet  
        mygame.gui.add_tweet(message)
        mygame.gui.update_twitter()
    if MG==True:
        f= open(FILENAME_MG,"a")
        f.write(" 586 - Played_DCard_Year_of_Plenty | "+str(input_plenty)+"\n")
        f.close()
    f= open(FILENAME_Log,"a")
    f.write(" 599 - Played_DCard_Year_of_Plenty | "+str(input_plenty)+"\n")
    f.close()
#    for rcard in mygame.players[HP_ID-1].rcards:
    idx=-1
    for i in input_plenty:
        idx+=1
        if idx==0:
            RCg+=input_plenty[0]
            player.turn_details_dcard[0]+=input_plenty[0]
        if idx==1:
            RCo+=input_plenty[1]
            player.turn_details_dcard[1]+=input_plenty[1]
        if idx==2:
            RCl+=input_plenty[2]
            player.turn_details_dcard[2]+=input_plenty[2]
        if idx==3:
            RCb+=input_plenty[3]
            player.turn_details_dcard[3]+=input_plenty[3]
        if idx==4:
            RCw+=input_plenty[4]
            player.turn_details_dcard[4]+=input_plenty[4]
        if idx==5:
            RCw+=input_plenty[5]
            player.turn_details_dcard[5]+=input_plenty[5]
    for dash in mygame.resource_card_dashboard:
        for z in dash.rp_game_player_view:
            if z[0]!=player.id and z[1]==player.id:   
                z[3]+=input_plenty[0]
                z[4]+=input_plenty[1]
                z[5]+=input_plenty[2]
                z[6]+=input_plenty[3]
                z[7]+=input_plenty[4]
    for rcard in player.rcards:
        rcard.grain=RCg
        rcard.ore=RCo
        rcard.wood=RCl
        rcard.brick=RCb
        rcard.wool=RCw
    #pygame.draw.rect(WIN, LGRAY, [880, 445, 296, 230])

    print(" 761 - dcard_logic.py | process_dcard_year_of_plenty_AI (after) | Player: "+str(player.color)+"| rcards_in_hand: ["+str(RCg)+","+str(RCo)+","+str(RCl)+","+str(RCb)+","+str(RCw)+"]")
    if MG==True:
        f= open(FILENAME_MG,"a")
        f.write(" 763 - dcard_logic.py | process_dcard_year_of_plenty_AI (after) | Player: "+str(player.color)+" rcards_in_hand: ["+str(RCg)+","+str(RCo)+","+str(RCl)+","+str(RCb)+","+str(RCw)+"]"+"\n")
        f.close()

    if NO_GUI_AT_ALL_TF==False:
        mygame.gui.set_mode_duo("DCard_Show", "Show_last_Turn", "DCard_Logic-284") 
        update_scoreboard(mygame)
        displayTDinfo(mygame)

    mygame.game_log([[1,"Played_DCard_Year_of_Plenty"], [2, mygame.sequence_number], [3, mygame.round], [4, mygame.turn], [14, 2], [15, -1], [18, player.id], [19, 5], [20, "Played_DCard"], [21, str(RCg)], [22, str(RCo)], [23, str(RCl)], [24, str(RCb)], [25, str(RCw)]])

    mygame.turn_details.validate_function_enough=True
#=========================================================================

#=========================================================================
def process_dcard_monopoly_HP(mygame): ##### input has format [g,o,w,b,w]

    if FNFREQ=="Y":
        f= open(FILENAME_Freq,"a")
        f.write(str(mygame.sequence_number)+" | "+str(mygame.state)+" | dcard_logic.py | process_dcard_monopoly_HP"+"\n")
        f.close()

    pygame.mixer.Sound.play(SOUND_PlayDcard)
    pygame.draw.rect(WIN, LGRAY, [880, 445, 296, 230])
    mygame.players[mygame.turn-1].dcard_summary[4][2]-=1
    mygame.players[mygame.turn-1].dcard_summary[4][3]+=1
    mygame.players[mygame.turn-1].number_of_dcards-=1
    for dcard in mygame.players[mygame.turn-1].dcards:
        if dcard.type_dcard=="monopoly":
            dcard.not_played-=1
            dcard.played+=1
            dcard.details_played.append("R"+str(mygame.round)+"/T"+str(mygame.turn))
    player_id=mygame.players[mygame.turn-1].id
    cumulated_count_monopolized_rcard=0
    message=[mygame.players[mygame.turn-1].id, "Played_DCard_Monopoly"] ##### Ties to Tweet  
    mygame.gui.add_tweet(message)
    mygame.gui.update_twitter()
    if MG==True:
        f= open(FILENAME_MG,"a")
        f.write(" 660 - Played_DCard_Monopoly"+"\n")
        f.close()
    f= open(FILENAME_Log,"a")
    f.write(" 663 - Played_DCard_Monopoly"+"\n")
    f.close()
    for player in mygame.players:
        if player.id!=player_id:
            count_monopolized_rcard=0
            for rcard in player.rcards:
                if mygame.turn_details.tile_type_selected_1==[1,0,0,0,0]:
                    count_monopolized_rcard=rcard.grain
                    player.turn_details_dcard=[-rcard.grain,0,0,0,0,0]
                    cumulated_count_monopolized_rcard+=count_monopolized_rcard
                    player.number_of_rcards-=count_monopolized_rcard
                    for dash in mygame.resource_card_dashboard:
                        for z in dash.rp_game_player_view:
                            if z[1]==player.id:   
                                z[2]-=count_monopolized_rcard
                    for sd in mygame.strategy_dashboard:
                        if sd.player_id==player.id:
                            sd.number_of_rcards-=count_monopolized_rcard
                    rcard.grain=0
                elif mygame.turn_details.tile_type_selected_1==[0,1,0,0,0,0]:
                    count_monopolized_rcard=rcard.ore
                    player.turn_details_dcard=[0,-rcard.ore,0,0,0]
                    cumulated_count_monopolized_rcard+=count_monopolized_rcard
                    player.number_of_rcards-=count_monopolized_rcard
                    for dash in mygame.resource_card_dashboard:
                        for z in dash.rp_game_player_view:
                            if z[1]==player.id:   
                                z[3]-=count_monopolized_rcard
                    for sd in mygame.strategy_dashboard:
                        if sd.player_id==player.id:
                            sd.number_of_rcards-=count_monopolized_rcard
                    rcard.ore=0
                elif mygame.turn_details.tile_type_selected_1==[0,0,1,0,0,0]:
                    count_monopolized_rcard=rcard.wood
                    player.turn_details_dcard=[0,0,-rcard.wood,0,0]
                    cumulated_count_monopolized_rcard+=count_monopolized_rcard
                    player.number_of_rcards-=count_monopolized_rcard
                    for dash in mygame.resource_card_dashboard:
                        for z in dash.rp_game_player_view:
                            if z[1]==player.id:   
                                z[4]-=count_monopolized_rcard
                    for sd in mygame.strategy_dashboard:
                        if sd.player_id==player.id:
                            sd.number_of_rcards-=count_monopolized_rcard
                    rcard.wood=0
                elif mygame.turn_details.tile_type_selected_1==[0,0,0,1,0,0]:
                    count_monopolized_rcard=rcard.brick
                    player.turn_details_dcard=[0,0,0,-rcard.brick,0]
                    cumulated_count_monopolized_rcard+=count_monopolized_rcard
                    rcard.brick=0
                    player.number_of_rcards-=count_monopolized_rcard
                    for dash in mygame.resource_card_dashboard:
                        for z in dash.rp_game_player_view:
                            if z[1]==player.id:   
                                z[5]-=count_monopolized_rcard
                    for sd in mygame.strategy_dashboard:
                        if sd.player_id==player.id:
                            sd.number_of_rcards-=count_monopolized_rcard
                elif mygame.turn_details.tile_type_selected_1==[0,0,0,0,1,0]:
                    count_monopolized_rcard=rcard.wool
                    player.turn_details_dcard=[0,0,0,0,-rcard.wool]
                    cumulated_count_monopolized_rcard+=count_monopolized_rcard
                    player.number_of_rcards-=count_monopolized_rcard
                    for dash in mygame.resource_card_dashboard:
                        for z in dash.rp_game_player_view:
                            if z[1]==player.id:   
                                z[6]-=count_monopolized_rcard
                    for sd in mygame.strategy_dashboard:
                        if sd.player_id==player.id:
                            sd.number_of_rcards-=count_monopolized_rcard
                    rcard.wool=0
                RCg=rcard.grain
                RCo=rcard.ore
                RCl=rcard.wood
                RCb=rcard.brick
                RCw=rcard.wool
                mygame.game_log([[1,"Played_DCard_Monopoly"], [2, mygame.sequence_number], [3, mygame.round], [4, mygame.turn], [14, player.number_of_rcards], [15, -1], [18, player.id], [19, 5], [20, "Played_DCard"], [21, str(RCg)], [22, str(RCo)], [23, str(RCl)], [24, str(RCb)], [25, str(RCw)]])
                mygame.log_turn_data2(["Played_DCard_Monopoly", player.id, mygame.turn_details.tile_type_selected_1, player.turn_details_dcard])
    for player in mygame.players:
        if player.id==player_id:
            for rcard in player.rcards:
                if mygame.turn_details.tile_type_selected_1==[1,0,0,0,0]:
                    rcard.grain+=cumulated_count_monopolized_rcard
                    player.turn_details_dcard=[rcard.grain,0,0,0,0,0]
                    player.number_of_rcards+=cumulated_count_monopolized_rcard
                    for dash in mygame.resource_card_dashboard:
                        for z in dash.rp_game_player_view:
                            if z[1]==player_id:   
                                z[2]+=cumulated_count_monopolized_rcard
                    for sd in mygame.strategy_dashboard:
                        if sd.player_id==player_id:
                            sd.number_of_rcards+=cumulated_count_monopolized_rcard
                            sd.number_of_dcards-=1
                elif mygame.turn_details.tile_type_selected_1==[0,1,0,0,0,0]:
                    rcard.ore+=cumulated_count_monopolized_rcard
                    player.turn_details_dcard=[0,rcard.ore,0,0,0]
                    player.number_of_rcards+=cumulated_count_monopolized_rcard
                    for dash in mygame.resource_card_dashboard:
                        for z in dash.rp_game_player_view:
                            if z[1]==player_id:   
                                z[3]+=cumulated_count_monopolized_rcard
                    for sd in mygame.strategy_dashboard:
                        if sd.player_id==player_id:
                            sd.number_of_rcards+=cumulated_count_monopolized_rcard
                            sd.number_of_dcards-=1
                elif mygame.turn_details.tile_type_selected_1==[0,0,1,0,0,0]:
                    rcard.wood+=cumulated_count_monopolized_rcard
                    player.turn_details_dcard=[0,0,rcard.wood,0,0]
                    player.number_of_rcards+=cumulated_count_monopolized_rcard
                    for dash in mygame.resource_card_dashboard:
                        for z in dash.rp_game_player_view:
                            if z[1]==player_id:   
                                z[4]+=cumulated_count_monopolized_rcard
                    for sd in mygame.strategy_dashboard:
                        if sd.player_id==player_id:
                            sd.number_of_rcards+=cumulated_count_monopolized_rcard
                            sd.number_of_dcards-=1
                elif mygame.turn_details.tile_type_selected_1==[0,0,0,1,0,0]:
                    rcard.brick+=cumulated_count_monopolized_rcard
                    player.turn_details_dcard=[0,0,0,rcard.brick,0]
                    player.number_of_rcards+=cumulated_count_monopolized_rcard
                    for dash in mygame.resource_card_dashboard:
                        for z in dash.rp_game_player_view:
                            if z[1]==player_id:   
                                z[5]+=cumulated_count_monopolized_rcard
                    for sd in mygame.strategy_dashboard:
                        if sd.player_id==player_id:
                            sd.number_of_rcards+=cumulated_count_monopolized_rcard
                            sd.number_of_dcards-=1
                elif mygame.turn_details.tile_type_selected_1==[0,0,0,0,1,0]:
                    rcard.wool+=cumulated_count_monopolized_rcard
                    player.turn_details_dcard=[0,0,0,0,rcard.wool]
                    player.number_of_rcards+=cumulated_count_monopolized_rcard
                    for dash in mygame.resource_card_dashboard:
                        for z in dash.rp_game_player_view:
                            if z[1]==player_id:   
                                z[6]+=cumulated_count_monopolized_rcard
                    for sd in mygame.strategy_dashboard:
                        if sd.player_id==player_id:
                            sd.number_of_rcards+=cumulated_count_monopolized_rcard
                            sd.number_of_dcards-=1
                # Update RCg, RCo, RCl, RCb, RCw
                RCg=rcard.grain
                RCo=rcard.ore
                RCl=rcard.wood
                RCb=rcard.brick
                RCw=rcard.wool
                mygame.game_log([[1,"Played_DCard_Monopoly"], [2, mygame.sequence_number], [3, mygame.round], [4, mygame.turn], [14, player.number_of_rcards], [15, -1], [18, player.id], [19, 5],  [20, "Played_DCard"], [21, str(RCg)], [22, str(RCo)], [23, str(RCl)], [24, str(RCb)], [25, str(RCw)]])
                mygame.log_turn_data2(["Played_DCard_Monopoly", player_id, mygame.turn_details.tile_type_selected_1, cumulated_count_monopolized_rcard])
    mygame.correct_rcards_player_view()
    mygame.turn_details.dcard_played_in_turn_TF=True
    mygame.turn_details.dcard_played_in_turn[4]+=1            
    #pygame.draw.rect(WIN, LGRAY, [880, 445, 296, 230])
    mygame.gui.set_mode_duo("DCard_Show", "Show_last_Turn", "DCard_Logic-456") 
    update_scoreboard(mygame)
    displayTDinfo(mygame)
    validate_buttons_HP(mygame)
#=========================================================================

#=========================================================================
def process_dcard_monopoly_AI(mygame, player, rcard_selected): ##### rc has format [g,o,w,b,w]

    if FNFREQ=="Y":
        f= open(FILENAME_Freq,"a")
        f.write(str(mygame.sequence_number)+" | "+str(mygame.state)+" | dcard_logic.py | process_dcard_ymonopoly_AI"+"\n")
        f.close()

    if NO_GUI_AT_ALL_TF==False:
        pygame.mixer.Sound.play(SOUND_PlayDcard)
        pygame.draw.rect(WIN, LGRAY, [880, 445, 296, 230])
    player.dcard_summary[4][2]-=1
    player.dcard_summary[4][3]+=1
    player.number_of_dcards-=1
    for dcard in player.dcards:
        if dcard.type_dcard=="monopoly":
            dcard.not_played-=1
            dcard.played+=1
            dcard.details_played.append("R"+str(mygame.round)+"/T"+str(mygame.turn))
    player_id=player.id
    cumulated_count_monopolized_rcard=0
    if NO_GUI_AT_ALL_TF==False:
        message=[player.id, "Played_DCard_Monopoly"] ##### Ties to Tweet  
        mygame.gui.add_tweet(message)
        mygame.gui.update_twitter()
    if MG==True:
        f= open(FILENAME_MG,"a")
        f.write(" 842 - Played_DCard_Monopoly | player: "+str(player.id)+" | rcard_selected: "+str(rcard_selected)+"\n")
        f.close()
    f= open(FILENAME_Log,"a")
    f.write(" 845 - Played_DCard_Monopoly"+"\n")
    f.close()
    for player in mygame.players:
        if player.id!=player_id:
            #count_monopolized_rcard=0
            for rcard in player.rcards:
                RCg=rcard.grain
                RCo=rcard.ore
                RCl=rcard.wood
                RCb=rcard.brick
                RCw=rcard.wool
            print(" 992 - dcard_logic.py | Played_DCard_Monopoly (before) | Player: "+str(player.color)+" rcards_in_hand: ["+str(RCg)+","+str(RCo)+","+str(RCl)+","+str(RCb)+","+str(RCw)+"]")
            if MG==True:
                f= open(FILENAME_MG,"a")
                f.write(" 994 - dcard_logic.py | Played_DCard_Monopoly (before) | Player: "+str(player.color)+" rcards_in_hand: ["+str(RCg)+","+str(RCo)+","+str(RCl)+","+str(RCb)+","+str(RCw)+"]"+"\n")
                f.close()
            mygame.game_log([[1,"Played_DCard_Monopoly"], [2, mygame.sequence_number], [3, mygame.round], [4, mygame.turn], [14, player.number_of_rcards], [18, player.id], [19, 5],  [20, "Played_DCard | Before"], [21, str(RCg)], [22, str(RCo)], [23, str(RCl)], [24, str(RCb)], [25, str(RCw)]])
            if rcard_selected==[1,0,0,0,0]:
                #count_monopolized_rcard=RCg
                cumulated_count_monopolized_rcard+=RCg
                player.turn_details_dcard=[-RCg,0,0,0,0,0]
                player.number_of_rcards-=RCg
                for dash in mygame.resource_card_dashboard:
                    for z in dash.rp_game_player_view:
                        if z[1]==player.id:   
                            z[2]-=RCg
                for sd in mygame.strategy_dashboard:
                    if sd.player_id==player.id:
                        sd.number_of_rcards-=RCg
                for rcard in player.rcards:
                    rcard.grain=0
            elif rcard_selected==[0,1,0,0,0]:
                #count_monopolized_rcard=RCo
                cumulated_count_monopolized_rcard+=RCo
                player.turn_details_dcard=[0,-RCo,0,0,0,0]
                cumulated_count_monopolized_rcard+=RCo
                player.number_of_rcards-=RCo
                for dash in mygame.resource_card_dashboard:
                    for z in dash.rp_game_player_view:
                        if z[1]==player.id:   
                            z[3]-=RCo
                for sd in mygame.strategy_dashboard:
                    if sd.player_id==player.id:
                        sd.number_of_rcards-=RCo
                for rcard in player.rcards:
                    rcard.ore=0
            elif rcard_selected==[0,0,1,0,0]:
                #count_monopolized_rcard=RCl
                cumulated_count_monopolized_rcard+=RCl
                player.turn_details_dcard=[0,0,-RCl,0,0,0]
                player.number_of_rcards-=RCl
                for dash in mygame.resource_card_dashboard:
                    for z in dash.rp_game_player_view:
                        if z[1]==player.id:   
                            z[4]-=RCl
                for sd in mygame.strategy_dashboard:
                    if sd.player_id==player.id:
                        sd.number_of_rcards-=RCl
                for rcard in player.rcards:
                    rcard.wood=0
            elif rcard_selected==[0,0,0,1,0]:
                #count_monopolized_rcard=RCb
                player.turn_details_dcard=[0,0,0,-RCb,0,0]
                cumulated_count_monopolized_rcard+=RCb
                player.number_of_rcards-=RCb
                for dash in mygame.resource_card_dashboard:
                    for z in dash.rp_game_player_view:
                        if z[1]==player.id:   
                            z[5]-=RCb
                for sd in mygame.strategy_dashboard:
                    if sd.player_id==player.id:
                        sd.number_of_rcards-=RCb
                for rcard in player.rcards:
                    rcard.brick=0
            elif rcard_selected==[0,0,0,0,1]:
                #count_monopolized_rcard=RCw
                player.turn_details_dcard=[0,0,0,0,-RCw,0]
                cumulated_count_monopolized_rcard+=RCw
                player.number_of_rcards-=RCw
                for dash in mygame.resource_card_dashboard:
                    for z in dash.rp_game_player_view:
                        if z[1]==player.id:   
                            z[6]-=RCw
                for sd in mygame.strategy_dashboard:
                    if sd.player_id==player.id:
                        sd.number_of_rcards-=RCw
                for rcard in player.rcards:
                    rcard.wool=0

            for rcard in player.rcards:
                RCg=rcard.grain
                RCo=rcard.ore
                RCl=rcard.wood
                RCb=rcard.brick
                RCw=rcard.wool

            mygame.game_log([[1,"Played_DCard_Monopoly"], [2, mygame.sequence_number], [3, mygame.round], [4, mygame.turn], [14, player.number_of_rcards], [18, player.id], [19, 5],  [20, "Played_DCard | After"], [21, str(RCg)], [22, str(RCo)], [23, str(RCl)], [24, str(RCb)], [25, str(RCw)]])
            mygame.log_turn_data2(["Played_DCard_Monopoly", player.id, rcard_selected, player.turn_details_dcard])
            print("1069 - dcard_logic.py | Played_DCard_Monopoly (after) | Player: "+str(player.color)+" rcards_in_hand: ["+str(RCg)+","+str(RCo)+","+str(RCl)+","+str(RCb)+","+str(RCw)+"]")
            if MG==True:
                f= open(FILENAME_MG,"a")
                f.write("1071 - dcard_logic.py | Played_DCard_Monopoly after) | Player: "+str(player.color)+" rcards_in_hand: ["+str(RCg)+","+str(RCo)+","+str(RCl)+","+str(RCb)+","+str(RCw)+"]"+"\n")
                f.close()

    for player in mygame.players:
        if player.id==player_id:
            for rcard in player.rcards:
                RCg=rcard.grain
                RCo=rcard.ore
                RCl=rcard.wood
                RCb=rcard.brick
                RCw=rcard.wool
            print("1081 - dcard_logic.py | Played_DCard_Monopoly (before) | Player: "+str(player.color)+"| rcards_in_hand: ["+str(RCg)+","+str(RCo)+","+str(RCl)+","+str(RCb)+","+str(RCw)+"]")
            if MG==True:
                f= open(FILENAME_MG,"a")
                f.write("1083 - dcard_logic.py | Played_DCard_Monopoly (before) | Player: "+str(player.color)+" rcards_in_hand: ["+str(RCg)+","+str(RCo)+","+str(RCl)+","+str(RCb)+","+str(RCw)+"]"+"\n")
                f.close()
            mygame.game_log([[1,"Played_DCard_Monopoly"], [2, mygame.sequence_number], [3, mygame.round], [4, mygame.turn], [14, player.number_of_rcards], [15, player.number_of_dcards], [18, player.id], [19, 5], [20, "Played_DCard | Before"], [21, str(RCg)], [22, str(RCo)], [23, str(RCl)], [24, str(RCb)], [25, str(RCw)]])
            if rcard_selected==[1,0,0,0,0]:
                player.turn_details_dcard=[cumulated_count_monopolized_rcard,0,0,0,0,0]
                player.number_of_rcards+=cumulated_count_monopolized_rcard
                for dash in mygame.resource_card_dashboard:
                    for z in dash.rp_game_player_view:
                        if z[1]==player_id:   
                            z[2]+=cumulated_count_monopolized_rcard
                for sd in mygame.strategy_dashboard:
                    if sd.player_id==player_id:
                        sd.number_of_rcards+=cumulated_count_monopolized_rcard
                        sd.number_of_dcards-=1
                for rcard in player.rcards:
                    rcard.grain+=cumulated_count_monopolized_rcard
            elif rcard_selected==[0,1,0,0,0]:
                player.turn_details_dcard=[0,cumulated_count_monopolized_rcard,0,0,0,0]
                player.number_of_rcards+=cumulated_count_monopolized_rcard
                for dash in mygame.resource_card_dashboard:
                    for z in dash.rp_game_player_view:
                        if z[1]==player_id:   
                            z[3]+=cumulated_count_monopolized_rcard
                for sd in mygame.strategy_dashboard:
                    if sd.player_id==player_id:
                        sd.number_of_rcards+=cumulated_count_monopolized_rcard
                        sd.number_of_dcards-=1
                for rcard in player.rcards:
                    rcard.ore+=cumulated_count_monopolized_rcard
            elif rcard_selected==[0,0,1,0,0]:
                player.turn_details_dcard=[0,0,cumulated_count_monopolized_rcard,0,0,0]
                player.number_of_rcards+=cumulated_count_monopolized_rcard
                for dash in mygame.resource_card_dashboard:
                    for z in dash.rp_game_player_view:
                        if z[1]==player_id:   
                            z[4]+=cumulated_count_monopolized_rcard
                for sd in mygame.strategy_dashboard:
                    if sd.player_id==player_id:
                        sd.number_of_rcards+=cumulated_count_monopolized_rcard
                        sd.number_of_dcards-=1
                for rcard in player.rcards:
                    rcard.wood+=cumulated_count_monopolized_rcard
            elif rcard_selected==[0,0,0,1,0]:
                player.turn_details_dcard=[0,0,0,cumulated_count_monopolized_rcard,0,0]
                player.number_of_rcards+=cumulated_count_monopolized_rcard
                for dash in mygame.resource_card_dashboard:
                    for z in dash.rp_game_player_view:
                        if z[1]==player_id:   
                            z[5]+=cumulated_count_monopolized_rcard
                for sd in mygame.strategy_dashboard:
                    if sd.player_id==player_id:
                        sd.number_of_rcards+=cumulated_count_monopolized_rcard
                        sd.number_of_dcards-=1
                for rcard in player.rcards:
                    rcard.brick+=cumulated_count_monopolized_rcard
            elif rcard_selected==[0,0,0,0,1]:
                player.turn_details_dcard=[0,0,0,0,cumulated_count_monopolized_rcard,0]
                player.number_of_rcards+=cumulated_count_monopolized_rcard
                for dash in mygame.resource_card_dashboard:
                    for z in dash.rp_game_player_view:
                        if z[1]==player_id:   
                            z[6]+=cumulated_count_monopolized_rcard
                for sd in mygame.strategy_dashboard:
                    if sd.player_id==player_id:
                        sd.number_of_rcards+=cumulated_count_monopolized_rcard
                        sd.number_of_dcards-=1
                for rcard in player.rcards:
                    rcard.wool+=cumulated_count_monopolized_rcard

            # Update RCg, RCo, RCl, RCb, RCw
            for rcard in player.rcards:
                RCg=rcard.grain
                RCo=rcard.ore
                RCl=rcard.wood
                RCb=rcard.brick
                RCw=rcard.wool

            print("1152 - dcard_logic.py | Played_DCard_Monopoly (after) | Player: "+str(player.color)+"| rcards_in_hand: ["+str(RCg)+","+str(RCo)+","+str(RCl)+","+str(RCb)+","+str(RCw)+"]")
            if MG==True:
                f= open(FILENAME_MG,"a")
                f.write("1154 - dcard_logic.py | Played_DCard_Monopoly (after) | Player: "+str(player.color)+" rcards_in_hand: ["+str(RCg)+","+str(RCo)+","+str(RCl)+","+str(RCb)+","+str(RCw)+"]"+"\n")
                f.close()

            mygame.game_log([[1,"Played_DCard_Monopoly"], [2, mygame.sequence_number], [3, mygame.round], [4, mygame.turn], [14, player.number_of_rcards], [15, -1], [18, player.id], [19, 5], [20, "Played_DCard | After"], [21, str(RCg)], [22, str(RCo)], [23, str(RCl)], [24, str(RCb)], [25, str(RCw)]])
            mygame.log_turn_data2(["Played_DCard_Monopoly", player_id, rcard_selected, cumulated_count_monopolized_rcard])

    #pygame.draw.rect(WIN, LGRAY, [880, 445, 296, 230])
    mygame.correct_rcards_player_view()
    mygame.turn_details.dcard_played_in_turn_TF=True
    mygame.turn_details.dcard_played_in_turn[4]+=1            
    mygame.gui.set_mode_duo("DCard_Show", "Show_last_Turn", "DCard_Logic-456") 
    if NO_GUI_AT_ALL_TF==False:
        update_scoreboard(mygame)
        displayTDinfo(mygame)
        if HUMAN_PLAYER==True and player.id in HP_ID:
            validate_buttons_HP(mygame)
#=========================================================================

#=========================================================================
def count_monopolized_rcards(mygame, player_id):

    if FNFREQ=="Y":
        f= open(FILENAME_Freq,"a")
        f.write(str(mygame.sequence_number)+" | "+str(mygame.state)+" | dcard_logic.py | count_monopolized_rcards"+"\n")
        f.close()

    count_monopolized_rcards = [0,0,0,0,0]
    for dash in mygame.resource_card_dashboard:
        for z in dash.rp_game_player_view:
            if z[0]==player_id:
                count_monopolized_rcards[0]+=z[2]
                count_monopolized_rcards[1]+=z[3]
                count_monopolized_rcards[2]+=z[4]
                count_monopolized_rcards[3]+=z[5]
                count_monopolized_rcards[4]+=z[6]
    if MG==True:
        f= open(FILENAME_MG,"a")
        f.write("dcard_logic.py | count_monopolized_rcards: "+str(count_monopolized_rcards)+"\n")
        f.close()
    return count_monopolized_rcards
#=========================================================================

#=========================================================================
#Not used
def play_dcard_AI_risk(mygame, player): ##### Player = AI-player or none Human Player


    def find_dcard_to_play(rcards_needed, R5):
        for i in range(5):
            rcards_short[i]=rcards_needed[i]-R5[i]
            if rcards_short[i]<0:
                rcards_short[i]=0
        total_short=0
        for i in range(5):
            if rcards_short[i]>=1:
                total_short+=rcards_short[i]
        rcards_in_surplus=[0,0,0,0,0]
        for i in range(5):
            if rcards_needed[i]-R5[i]<0:
                rcards_in_surplus[i]=-rcards_short[i]
        rcards_exceeding_trade_ratio=[0,0,0,0,0]
        for i in range(5):
            if rcards_in_surplus[i]>=player.trade_ratio[i]:
                rcards_exceeding_trade_ratio[i]=math.floor(rcards_in_surplus[i]/player.trade_ratio[i])
        total_exceeding=0
        for i in range(5):
            if rcards_exceeding_trade_ratio[i]>=1:
                total_exceeding+=rcards_exceeding_trade_ratio[i]
        if total_exceeding>=total_short:
            return [True, "No_Dcard_needed", []]
        elif total_exceeding-total_short==2 and player.dcard_summary[2][2]>=1:
            if rcards_short[2]==1 and rcards_short[3]==1: 
                return [True, "two_free_roads", []] ##### Build last (only 1) road with dacard: two_free_roads and build 2nd road based on new strategy
        elif total_exceeding-total_short<=2 and player.dcard_summary[3][2]>=1:
            return [True, "year_of_plenty", rcards_short]
        else:
            return [False, total_short, rcards_short] ##### cum_tot_short has format 9 and rcards_short has format [0,0,0,0,0] 

    if FNFREQ=="Y":
        f= open(FILENAME_Freq,"a")
        f.write(str(mygame.sequence_number)+" | "+str(mygame.state)+" | dcard_logic.py | play_dcard_AI_risk"+"\n")
        f.close()

    if player.dcard_summary[1][2]>=1: ##### knight
    # Play Knight before or after DR
        pass
    elif player.dcard_summary[2][2]>=1 or player.dcard_summary[3][2]>=1: ##### two_free_roads OR year_of_plenty
        strategy=Player.strategy_in_list(player,"T2")
        rcards=Player.rcards_in_hand(player)
        R5=rcards[0]
        rcards_short=[0,0,0,0,0]
        if strategy[0]==1 and player.dcard_summary[2][2]>=1:
            process_dcard_two_free_roads_AI(mygame, player)
        if strategy[1]==1 or strategy[3]==1:
            for outlook in player.outlook:
                if outlook.next_settlement_or_new_settlement==3: ##### prio for next_settlement
                    if (player.risk_for_next_settlement[0]=="High" or player.risk_for_next_settlement[0]=="Neutral") and player.risk_for_next_settlement[1]=="Low":
                        dcard_to_play=find_dcard_to_play([1,1,0,0,1],R5)
                        if MG==True:
                            f= open(FILENAME_MG,"a")
                            f.write("1092 - dcard_logic.py | play_dcard_AI_risk | dcard_to_play: "+str(dcard_to_play)+"\n")
                            f.close()
                        process_dcard_year_of_plenty_AI(mygame, player, dcard_to_play[2])
                elif outlook.next_settlement_or_new_settlement==7: ##### prio for new_settlement
                    if (player.risk_for_new_settlement[0]=="High" or player.risk_for_new_settlement[0]=="Neutral") and player.risk_for_new_settlement[2]=="Low":
                        dcard_to_play=find_dcard_to_play([1,1,0,0,1],R5)
                        if MG==True:
                            f= open(FILENAME_MG,"a")
                            f.write("1099 - dcard_logic.py | play_dcard_AI_risk | dcard_to_play: "+str(dcard_to_play)+"\n")
                            f.close()
                        process_dcard_year_of_plenty_AI(mygame, player, dcard_to_play[2])
#=========================================================================

#=========================================================================
##### Tied to function process_dcard_monopoly_AI()    
def find_strongest_opponents(mygame, player):

    if FNFREQ=="Y":
        f= open(FILENAME_Freq,"a")
        f.write(str(mygame.sequence_number)+" | "+str(mygame.state)+" | dcard_logic.py | find_strongest_opponents"+"\n")
        f.close()

    virtual_vps = [0,0,0,0] ##### According to Mark Oxer every unplayed DCrads is perceived as a potentiol vp
    idx=-1
    for sd in mygame.strategy_dashboard:
        idx+=1
        virtual_vps[idx]=sd.victory_points+sd.number_of_dcards

    # Find the maximum value in the list
    max_value = max(virtual_vps)
    
    # Find all indices where the maximum value occurs
    max_indices = [index for index, value in enumerate(virtual_vps) if value == max_value]

    player_is_leader=False
    player_is_only_leader=False
    if player.id-1 in max_indices:
        player_is_leader=True
        if len(max_indices)==1:
            player_is_only_leader=True

    if player_is_only_leader==True:
        virtual_vps[player.id-1]=0
        # Find the next maximum value in the list
        next_max_value = max(virtual_vps)
        
        # Find all indices where the maximum value occurs
        strongest_opponents = [index for index, value in enumerate(virtual_vps) if value == next_max_value]
    elif player_is_leader==True and player_is_only_leader==False:
        strongest_opponents=[]
        for i in max_indices:
            if i!=player.id-1:
                strongest_opponents.append(i)
    elif player_is_leader==False:
        strongest_opponents=max_indices

    return strongest_opponents
#=========================================================================

#=========================================================================
def when_to_play_knight_by_AI(mygame, player, before_DR): ##### Player = AI-player or none Human Player | before_DR is before Dice Roll

    def total_turns():
        result=0
        if mygame.round-1>0:
            result=mygame.round-1* len(mygame.players)+mygame.turn
        else:
            result=mygame.turn
        return result

    for tile in mygame.board.tiles:
        if tile.face=="Robber":
            intersections_on_tile=[]
            current_tile_id=tile.id
            for corner in tile.corners:
                intersections_on_tile.append(corner.intersection)
                print("intersections_on_tile: "+str(intersections_on_tile))
            break

    if FNFREQ=="Y":
        f= open(FILENAME_Freq,"a")
        f.write(str(mygame.sequence_number)+" | "+str(mygame.state)+" | dcard_logic.py | when_to_play_knight_by_AI"+"\n")
        f.close()

    strategy=Player.strategy_in_list(player,"T1")
    if before_DR==True and strategy[6]==1: ##### Largest Army
        has_overlap_settlements = bool(set(player.settlements_on_board) & set(intersections_on_tile))
        print("has_overlap_settlements: "+str(has_overlap_settlements))
        has_overlap_cities = bool(set(player.cities_on_board) & set(intersections_on_tile))
        print("has_overlap_cities: "+str(has_overlap_cities))
        if has_overlap_settlements==True or has_overlap_cities==True: ##### Robber is on tile having Settlement or City owned by Player
            process_dcard_knight(mygame, player)
    # elif before_DR==False and strategy_in_list(player,"T1")==[0,0,0,0,0,0,1]: ##### Largest Army
    #     process_dcard_knight(mygame, player)
    # else: 
    #     # Step 1: Find tile_id having Robber
    #     # Step 2: Find the probability of current_tile_id
    #     current_tile_id=mygame.previous_tile_having_robber[0]
    #     probability_to_find = next((sublist[1] for sublist in mygame.robber_tile_probabilities if sublist[0] == current_tile_id), None)
        
    #     # Step 3: Find the lowest index of a sublist with the same robber_tile_probabilities
    #     if probability_to_find is not None:
    #         lowest_index = next((i for i, sublist in enumerate(mygame.robber_tile_probabilities) if sublist[1] == probability_to_find), -1)
    #     else:
    #         lowest_index = -1
    #     if lowest_index<4: ##### If current_tile_id is not in Top 4, it's not necessary to play Dcard "Knight"
    #         process_dcard_knight(mygame, player) 
#=========================================================================

#=========================================================================
def play_dcard_by_AIplayer_TF(mygame, player): ##### Player = AI-player or none Human Player
    

    def find_rcards_needed_for_buy_dcard(rcards_needed, rcard_short):
        if rcards_short[2]<=rcards_needed[2]-1 and rcards_short[3]<=rcards_needed[3]-1:
            return True
        else:
            return False
        
    def find_rcards_short(rcards_needed, rcards_in_hand):
        for i in range(5):
            rcards_short[i]=rcards_needed[i]-rcards_in_hand[i]
            if rcards_short[i]<0:
                rcards_short[i]=0
        total_short=0
        for i in range(5):
            if rcards_short[i]>=1:
                total_short+=rcards_short[i]
        rcards_in_surplus=[0,0,0,0,0]
        for i in range(5):
            if rcards_in_hand[i]-rcards_needed[i]>0:
                rcards_in_surplus[i]=rcards_in_hand[i]-rcards_needed[i]
        rcards_exceeding_trade_ratio=[0,0,0,0,0]
        for i in range(5):
            if rcards_in_surplus[i]>=player.trade_ratio[i]:
                rcards_exceeding_trade_ratio[i]=math.floor(rcards_in_surplus[i]/player.trade_ratio[i])
        total_exceeding=0
        for i in range(5):
            if rcards_exceeding_trade_ratio[i]>=1:
                total_exceeding+=rcards_exceeding_trade_ratio[i]
        total_yop=total_short-total_exceeding
        return [total_yop, total_short, rcards_short]

    def find_dcard_to_play(strategy, rcards_needed, rcards_in_hand):
        
        def pick_first_x_rcards(x, rcards_short): ##### x = number of cards you want to select | golbw = grain, ore, lumber, brick, wool
            x_selected_rcards=[0,0,0,0,0]
            count_selected_rcards=0
            for i in range(5):
                if rcards_short[i]>=1 and count_selected_rcards<x:
                    if rcards_short[i]<=x-count_selected_rcards:
                        x_selected_rcards[i]+=rcards_short[i]
                        count_selected_rcards+=rcards_short[i]
                    else:
                        x_selected_rcards[i]+=x-count_selected_rcards
                        count_selected_rcards=x
            return x_selected_rcards
        
        result_find_rcards_short=find_rcards_short(rcards_needed, rcards_in_hand)
        total_yop=result_find_rcards_short[0]
        total_short=result_find_rcards_short[1]
        rcards_short=result_find_rcards_short[2]
        print("1454 - dacrd_logic.py | find_dcard_to_play | result_find_rcards_short: "+str(result_find_rcards_short))
        if total_yop<=0:
            return [True, "No_Dcard_needed", []]
        elif total_yop>0 and player.dcard_summary[2][2]>=1:
#            if rcards_short[2]>=1 and rcards_short[3]>=1: 
            return [True, "two_free_roads", []]
        elif total_yop>=2 and player.dcard_summary[3][2]>=1:
            two_rcards_to_select=find_rcards_to_select(strategy, 2, rcards_short)
            return [True, "year_of_plenty", two_rcards_to_select]
        elif total_yop==1 and player.dcard_summary[3][2]>=1:
            if total_short>2:
                pick_first_x_rcards(2, rcards_short)
            elif total_short==2: ##### Use total excceding for TwB
                return [True, "year_of_plenty", rcards_short]
            else:
                two_rcards_to_select=find_rcards_to_select(strategy, 1, rcards_short)
                return [True, "year_of_plenty", two_rcards_to_select]
        else:
            return [False] 

    def find_rcards_to_select(strategy, total_yop, rcards_short):

        def select_x_rcards(x, rcards_short): ##### x = number of cards you want to select          
            count_x=0
            selected_rcards=[0,0,0,0,0]
            amended_rcards_short=[0,0,0,0,0]
            for i in range (0,5):
                amended_rcards_short[i]=rcards_short[i]
            mem_count_x=0    
            while count_x<x:
                if amended_rcards_short==[0,0,0,0,0]:
                    mem_count_x=count_x
                    count_x=x
                else:    
                    max_short=max(amended_rcards_short)
                    max_indices = [index for index, value in enumerate(amended_rcards_short) if value == max_short]
                    if len(max_indices)>=1:
                        pips=player.pips
                        relevant_pips=[]
                        for i in range(0,5):
                            if i in max_indices:
                                relevant_pips.append(pips[i])
                            else:
                                relevant_pips.append(99)
                        min_pips=min(relevant_pips)
                        min_indices = [index for index, value in enumerate(relevant_pips) if value == min_pips]
                        selected_rcards[min_indices[0]]+=1
                        amended_rcards_short[min_indices[0]]-=1
                        count_x+=1
            if mem_count_x>0:
                count_x=mem_count_x
                if count_x<x:
                    most_scarce=min(mygame.TW_type_occupied)    
                    most_scarce_indices = [index for index, value in enumerate(mygame.TW_type_occupied) if value == most_scarce]
                    if len(most_scarce_indices)==1:
                        selected_rcards[most_scarce_indices[0]]+=(x-count_x)
                        count_x=x
                    elif len(most_scarce_indices)>1:
                        if len(most_scarce_indices)>=(x-count_x):
                            for i in most_scarce_indices:
                                selected_rcards[i]+=1
                                count_x+=1
                        else:       
                            idx=-1
                            while count_x<x:
                                idx+=1
                                selected_rcards[most_scarce_indices[idx]]+=1
                                count_x+=1
                        if count_x<x:
                            selected_rcards[most_scarce_indices[0]]+=(x-count_x)
                            count_x=x
            return [count_x, selected_rcards] 

        def pick_first_x_rcards(x, rcards_short): ##### x = number of cards you want to select | golbw = grain, ore, lumber, brick, wool
            x_selected_rcards=[0,0,0,0,0]
            count_selected_rcards=0
            for i in range(5):
                if rcards_short[i]>=1 and count_selected_rcards<x:
                    if rcards_short[i]<=x-count_selected_rcards:
                        x_selected_rcards[i]+=rcards_short[i]
                        count_selected_rcards+=rcards_short[i]
                    else:
                        x_selected_rcards[i]+=x-count_selected_rcards
                        count_selected_rcards=x
            return x_selected_rcards

        rcards_short_original=[0,0,0,0,0]
        for i in range(5):
            rcards_short_original[i]+=rcards_short[i]
        rc_five_new=[0,0,0,0,0]
        for i in range(5):
            rc_five_new[i]+=rc_five[i]
        # total==2 and total_short==2 -> rcards_to_select zijn bekend
        # total==2 and total_short>2 -> rcards_to_select zijn bekend + TwB
        if total_yop==2:
            two_selected_rcards=pick_first_x_rcards(2, rcards_short) ##### Player has sufficient rcards; maening the racrds to select for DCard YOP is not super relevant (missing rcard can be retrieved via TwB)
            if MG==True:
                f= open(FILENAME_MG,"a")
                f.write("1316 - dcard_logic.py | play_dcard_by_AIplayer_TF | find_rcards_to_select | two_selected_rcards: "+str(two_selected_rcards)+"\n")
                f.close()
            return two_selected_rcards
        # total==1 and total_short==1 -> obv strategy nog 1x rcard selecteren
        # total==1 and total_short>1 -> obv strategy nog 1x rcard selecteren + TwB
        elif total_yop==1:
            if strategy=="LA":
                rcards_needed=[1,1,0,0,1]
            elif strategy=="LR":
                rcards_needed=[0,0,1,1,0]
            elif strategy=="NewS":
                rcards_needed=[1,0,1,1,1]
            print("1349 - dcard_logic.py | play_dcard_by_AIplayer_TF | find_rcards_to_select | rc_five_new: "+str(rc_five_new)+"\n")
            print("1350 - dcard_logic.py | play_dcard_by_AIplayer_TF | find_rcards_to_select | rcards_short: "+str(rcards_short)+"\n")
            print("1351 - dcard_logic.py | play_dcard_by_AIplayer_TF | find_rcards_to_select | rcards_needed: "+str(rcards_needed)+"\n")
            for i in range(5):
                rc_five_new[i]+=rcards_short[i]
                rc_five_new[i]-=rcards_needed[i]
            rcards_short2=find_rcards_short(rcards_needed, rc_five_new)
            if rcards_short2[1]>=2: ##### Format: [total_yop, total_short, rcards_short]
                one_selected_rcard=select_x_rcards(1, rcards_short2[2]) ##### Format: [count_x, selected_rcards] 
                if MG==True:
                    f= open(FILENAME_MG,"a")
                    f.write("1334 - dcard_logic.py | play_dcard_by_AIplayer_TF | find_rcards_to_select | one_selected_rcard: "+str(one_selected_rcard)+"\n")
                    f.close()
                two_selected_rcards=[0,0,0,0,0]
                for i in range (0,5):
                    two_selected_rcards[i]+=rcards_short_original[i] ##### Add result of 1st and 2nd search together
                    two_selected_rcards[i]+=one_selected_rcard[1][i]
                if MG==True:
                    f= open(FILENAME_MG,"a")
                    f.write("1339 - dcard_logic.py | play_dcard_by_AIplayer_TF | find_rcards_to_select | two_selected_rcards: "+str(two_selected_rcards)+"\n")
                    f.close()
                return two_selected_rcards
            elif rcards_short2[1]==1:
                two_selected_rcards=[0,0,0,0,0]
                for i in range (0,5):
                    two_selected_rcards[i]+=rcards_short[i] ##### Add result of 1st and 2nd search together
                    two_selected_rcards[i]+=rcards_short2[2][i]
                if MG==True:
                    f= open(FILENAME_MG,"a")
                    f.write("1348 - dcard_logic.py | play_dcard_by_AIplayer_TF | find_rcards_to_select | two_selected_rcards: "+str(two_selected_rcards)+"\n")
                    f.close()
                return two_selected_rcards
            elif rcards_short2[0]==0:
                two_selected_rcards=select_x_rcards(2, rcards_short2[2])
                if MG==True:
                    f= open(FILENAME_MG,"a")
                    f.write("1354 - dcard_logic.py | play_dcard_by_AIplayer_TF | find_rcards_to_select | two_selected_rcards: "+str(two_selected_rcards)+"\n")
                    f.close()
                return two_selected_rcards
            else:
                most_scarce=min(mygame.TW_type_occupied)    
                most_scarce_indices = [index for index, value in enumerate(mygame.TW_type_occupied) if value == most_scarce]
                one_selected_rcard=[most_scarce_indices[0]] ##### Note: NOT calling select_x_rcards() here!!!
                if MG==True:
                    f= open(FILENAME_MG,"a")
                    f.write("1362 - dcard_logic.py | play_dcard_by_AIplayer_TF | find_rcards_to_select | one_selected_rcard: "+str(one_selected_rcard)+"\n")
                    f.close()
                two_selected_rcards=[0,0,0,0,0]
                for i in range (0,5):
                    two_selected_rcards[i]+=rcards_short[i] ##### Add result of 1st and 2nd search together
                    two_selected_rcards[i]+=one_selected_rcard[i]
                if MG==True:
                    f= open(FILENAME_MG,"a")
                    f.write("1367 - dcard_logic.py | play_dcard_by_AIplayer_TF | find_rcards_to_select | two_selected_rcards: "+str(two_selected_rcards)+"\n")
                    f.close()
                return two_selected_rcards
        
    if FNFREQ=="Y":
        f= open(FILENAME_Freq,"a")
        f.write(str(mygame.sequence_number)+" | "+str(mygame.state)+" | dcard_logic.py | play_dcard_by_AIplayer_TF"+"\n")
        f.close()

    found_dcard_to_play=False
    max_dcard=max(mygame.turn_details.dcard_played_in_turn)
    strategy=Player.strategy_in_list(player,"T1")
    if mygame.turn_details.dice_roll>0 and max_dcard==0: ##### No dcard played in this turn yet
        if player.dcard_summary[4][2]>=1: ##### monopoly
            if mygame.state!="Early game":
                monopolized_rcards=count_monopolized_rcards(mygame, player.id)
                # Find the maximum value and its index
                max_value = max(monopolized_rcards)
                max_index = monopolized_rcards.index(max_value)
                rcard_selected = [0,0,0,0,0]
                rcard_selected[max_index]=1
                if max_value>12:
                    if MG==True:
                        f= open(FILENAME_MG,"a")
                        f.write("1214 - dcard_logic.py | play_dcard_by_AIplayer_TF | max_value>12 | rcard_selected: "+str(rcard_selected)+"\n")
                        f.close()
                    process_dcard_monopoly_AI(mygame, player, rcard_selected)
                    found_dcard_to_play=True
                elif max_value>8:
                    strongest_opponents=find_strongest_opponents(mygame, player)
                    for dash in mygame.resource_card_dashboard:
                        for z in dash.rp_game_player_view:
                            if z[0] in strongest_opponents and z[max_index+3]>4:
                                if MG==True:
                                    f= open(FILENAME_MG,"a")
                                    f.write("1224 - dcard_logic.py | play_dcard_by_AIplayer_TF | max_value>8 | strongest_opponent: "+str(strongest_opponents)+" | rcard_selected: "+str(rcard_selected)+"\n")
                                    f.close()
                                process_dcard_monopoly_AI(mygame, player, rcard_selected)
                                found_dcard_to_play=True
                                break
        if (player.dcard_summary[2][2]==1 and mygame.state=="Early Game") and found_dcard_to_play==False: ##### Play DCard two_free_roads is more important that playing DCard Knight in Ëarly Game"
            process_dcard_two_free_roads_AI(mygame, player)
            found_dcard_to_play=True
        if (player.dcard_summary[1][2]==1 and strategy[6]==1) and found_dcard_to_play==False: ##### Strategy = Largest Army
            process_dcard_knight(mygame, player)
            found_dcard_to_play=True
        elif player.dcard_summary[1][2]>=1 and found_dcard_to_play==False: ##### Knights
            process_dcard_knight(mygame, player)
            found_dcard_to_play=True
                        
    if mygame.turn_details.dcard_played_in_turn_TF==False:
        rcards=Player.rcards_in_hand(player)
        rc_five=rcards[0]
        rcards_short=[0,0,0,0,0]
        if strategy[4]==1 or strategy[6]==1: ##### Dcard or Largest Army
            if player.dcard_summary[1][2]>=1: ##### Knights
                process_dcard_knight(mygame, player)
                found_dcard_to_play=True
            else:    
                dcard_to_play=find_dcard_to_play("LA", [1,1,0,0,1], rc_five) ##### Example: [True, "year_of_plenty", two_rcards_to_select], where two_rcards_to_select = [total_yop, total_short, rcards_short]
                if MG==True:
                    f= open(FILENAME_MG,"a")
                    f.write("1290 - dcard_logic.py | play_dcard_by_AIplayer_TF | dcard_to_play: "+str(dcard_to_play)+"\n")
                    f.close()
                if dcard_to_play!=None:
                    if dcard_to_play[0]==True:
                        if dcard_to_play[1]=="year_of_plenty": ##### Dcard or Largest Army
                            process_dcard_year_of_plenty_AI(mygame, player, dcard_to_play[2])
                            found_dcard_to_play=True
                            # if dcard_to_play[2][0]==1: ##### total_yop
                            #     selected_rcards=find_rcards_to_select("LA", dcard_to_play[2][0], dcard_to_play[2][2])
                            #     process_dcard_year_of_plenty_AI(mygame, player, selected_rcards)
                            #     found_dcard_to_play=True
                            # elif dcard_to_play[2]==2:
                            #     process_dcard_year_of_plenty_AI(mygame, player, dcard_to_play[2][0], dcard_to_play[2][2])
                            #     found_dcard_to_play=True
        elif strategy[0]==1 or strategy[5]==1: ##### (Longest) Road
            dcard_to_play=find_dcard_to_play("LR", [0,0,1,1,0], rc_five) ##### Example: [True, "year_of_plenty", two_rcards_to_select], where two_rcards_to_select = [total_yop, total_short, rcards_short]
            if MG==True:
                f= open(FILENAME_MG,"a")
                f.write("1298 - dcard_logic.py | play_dcard_by_AIplayer_TF | dcard_to_play: "+str(dcard_to_play)+"\n")
                f.close()
            if dcard_to_play[0]==True:
                if dcard_to_play[1]=="two_free_roads":
                    process_dcard_two_free_roads_AI(mygame, player)
                    found_dcard_to_play=True
                elif dcard_to_play[1]=="year_of_plenty":
                    process_dcard_year_of_plenty_AI(mygame, player, dcard_to_play[2])
                    found_dcard_to_play=True
                    # if dcard_to_play[2][0]==1: ##### total_yop
                    #     selected_rcards=find_rcards_to_select("LR", dcard_to_play[2][0], dcard_to_play[2][2])
                    #     process_dcard_year_of_plenty_AI(mygame, player, selected_rcards)
                    #     found_dcard_to_play=True
                    # elif dcard_to_play[2]==2:
                    #     process_dcard_year_of_plenty_AI(mygame, player, dcard_to_play[2][0], dcard_to_play[2][2])
                    #     found_dcard_to_play=True
        else:
            for outlook in player.outlook:
                if outlook.overall_prio[:5]=="NextS":
                    dcard_to_play=find_dcard_to_play("NextS", [1,0,1,1,1], rc_five) ##### Example: [True, "year_of_plenty", two_rcards_to_select], where two_rcards_to_select = [total_yop, total_short, rcards_short]
                    if MG==True:
                        f= open(FILENAME_MG,"a")
                        f.write("1310 - dcard_logic.py | play_dcard_by_AIplayer_TF | dcard_to_play: "+str(dcard_to_play)+"\n")
                        f.close()
                    if dcard_to_play[0]==True:
                        if dcard_to_play[1]=="year_of_plenty":
                            selected_rcards=find_rcards_to_select("NextS", dcard_to_play[2][0], dcard_to_play[2][2])
                            process_dcard_year_of_plenty_AI(mygame, player, selected_rcards)
                            found_dcard_to_play=True
                if outlook.overall_prio[:5]=="NextC":
                    dcard_to_play=find_dcard_to_play("NextC", [2,3,0,0,0], rc_five) ##### Example: [True, "year_of_plenty", two_rcards_to_select], where two_rcards_to_select = [total_yop, total_short, rcards_short]
                    if MG==True:
                        f= open(FILENAME_MG,"a")
                        f.write("1318 - dcard_logic.py | play_dcard_by_AIplayer_TF | dcard_to_play: "+str(dcard_to_play)+"\n")
                        f.close()
                    if dcard_to_play[0]==True and (dcard_to_play[1]=="year_of_plenty" and len(dcard_to_play)==3):
                        selected_rcards=find_rcards_to_select("NextC", dcard_to_play[2][0], dcard_to_play[2][2])
                        process_dcard_year_of_plenty_AI(mygame, player, selected_rcards)
                        found_dcard_to_play=True
                if outlook.overall_prio[:4]=="NewS" or (outlook.overall_prio[:7]=="NxS<NwS" or outlook.overall_prio[:7]=="NxC<NwS"):
                    distance=outlook.distance_new_settlement1[0]
                    dcard_to_play=find_dcard_to_play("NewS", [1,0,distance+1,distance+1,1], rc_five) ##### Example: [True, "year_of_plenty", two_rcards_to_select], where two_rcards_to_select = [total_yop, total_short, rcards_short]
                    if MG==True:
                        f= open(FILENAME_MG,"a")
                        f.write("1327 - dcard_logic.py | play_dcard_by_AIplayer_TF | dcard_to_play: "+str(dcard_to_play)+"\n")
                        f.close()
                    if dcard_to_play[0]==True:
                        if dcard_to_play[1]=="two_free_roads":
                            process_dcard_two_free_roads_AI(mygame, player)
                            found_dcard_to_play=True
                        elif dcard_to_play[1]=="year_of_plenty":
                            process_dcard_year_of_plenty_AI(mygame, player, dcard_to_play[2])
                            found_dcard_to_play=True
                            # selected_rcards=find_rcards_to_select("NewS", dcard_to_play[2][0], dcard_to_play[2][2])
                        elif dcard_to_play[0]==False and (player.dcard_summary[2][2]>=1  and len(dcard_to_play)==3):
                            if (dcard_to_play[2][2][2]<=distance and dcard_to_play[2[2]][2]>=2) and (dcard_to_play[2][2][3]<=distance and dcard_to_play[2][2][3]>=2):
                                process_dcard_two_free_roads_AI(mygame, player)
                                found_dcard_to_play=True
    return found_dcard_to_play
    # elif player.dcard_summary[2][2]>=1 or player.dcard_summary[3][2]>=1: ##### two_free_roads OR year_of_plenty
    #     if Player.strategy_in_list(player,"T1")==[0,0,0,0,1,0,0]: ##### Dcard
    #         if player.dcard_summary[3][2]>=1:
    #             process_dcard_year_of_plenty_AI(mygame, player)
    #     elif Player.strategy_in_list(player,"T1")==[1,0,0,0,0,0,0] or Player.strategy_in_list(player,"T1")==[0,0,0,0,0,1,0]: ##### Longest Road
    #         if player.dcard_summary[2][2]>=1:
    #             process_dcard_two_free_roads(mygame, player)
    #         elif player.dcard_summary[3][2]>=1:   
    #             process_dcard_year_of_plenty_AI(mygame, player)
    #     elif Player.strategy_in_list(player,"T1")==[0,0,0,0,0,0,1]: ##### Largest Army
    #         if player.dcard_summary[1][2]<1: ##### Knight
    #             rcards_needed=[1,1,0,0,1]
    #             dcard_to_play=find_dcard_to_play(rcards_needed)
    #             if dcard_to_play[0]==True and dcard_to_play[1]=="year_of_plenty":
    #                 process_dcard_year_of_plenty_AI(mygame, player)
    #     else:
    #         rcards_in_hand=Player.rcards_in_hand(player)
    #         rcards_short=[0,0,0,0,0]
    #         for outlook in player.outlook:
    #             if outlook.overall_prio=="NextS":
    #                 rcards_needed=[1,0,1,1,1]
    #                 dcard_to_play=find_dcard_to_play(rcards_needed)
    #                 if dcard_to_play[0]==True and dcard_to_play[1]=="year_of_plenty":
    #                     process_dcard_year_of_plenty_AI(mygame, player)
    #             elif outlook.overall_prio=="NextC":
    #                 rcards_needed=[2,3,0,0,0]
    #                 dcard_to_play=find_dcard_to_play(rcards_needed)
    #                 if dcard_to_play[0]==True and dcard_to_play[1]=="year_of_plenty":
    #                     process_dcard_year_of_plenty_AI(mygame, player)
    #             elif outlook.overall_prio=="NewS" or (outlook.overall_prio=="NxS<NwS" or outlook.overall_prio=="NxC<NwS"):
    #                 distance=outlook.distance_new_settlement1[0]
    #                 rcards_needed=[1,0,distance+1,distance+1,1]
    #                 dcard_to_play=find_dcard_to_play(rcards_needed)
    #                 if dcard_to_play[0]==True and dcard_to_play[1]=="two_free_roads":
    #                     process_dcard_two_free_roads(mygame, player)
    #                 elif dcard_to_play[0]==True and dcard_to_play[1]=="year_of_plenty":
    #                     process_dcard_year_of_plenty_AI(mygame, player)
    #                 elif dcard_to_play[0]==False and player.dcard_summary[2][2]>=1:
    #                     if (rcards_short[2]<=distance and rcards_short[2]>=2) and (rcards_short[3]<=distance and rcards_short[3]>=2):
    #                         process_dcard_two_free_roads(mygame, player)
#=========================================================================
    
