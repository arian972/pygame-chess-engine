
DIMENSION = 8

"""
This class is responsible for storing all the information about the curretn state of a chess game.
It will laso b ersponsible for determining the valid moves at the current state. It will laso keep a move log.
"""
class GameState():
    def __init__(self):
        #board i an 8x8 2d list. Each element of th elist has 2 characters.
        #The first character represents the color of the piece, 'b' or 'w'
        #The second character represents the type of the piece, 'K', 'Q', 'R', 'B', 'K', 'P'
        #"--" represents an empty space with no piece
        
        self.board = [
            ["bR", "bN", "bB", "bQ", "bK", "bB", "bN", "bR"],
            ["bP", "bP", "bP", "bP", "bP", "bP", "bP", "bP"],
            ["--", "--", "--", "--", "--", "--", "--", "--"],
            ["--", "--", "--", "--", "--", "--", "--", "--"],
            ["--", "--", "--", "--", "--", "--", "--", "--"],
            ["--", "--", "--", "--", "--", "--", "--", "--"],
            ["wP", "wP", "wP", "wP", "wP", "wP", "wP", "wP"],
            ["wR", "wN", "wB", "wQ", "wK", "wB", "wN", "wR"]
        ]  

        self.moveFunctions = {"P":self.getPawnMoves, "R":self.getRookMoves, "N":self.getKnightMoves, 
                              "B":self.getBishopMoves, "Q":self.getQueenMoves, "K":self.getKingMoves}

        self.whiteToMove = True
        self.moveLog = []
        self.whiteKingLocation = (7, 4)
        self.blackKingLocation = (0, 4)
        self.checkmate = False
        self.stalemate = False
        self.enpassantPossible = () #oordinates for the square where en passant capture is possible
        self.currentCastlingRight = CastleRights(True, True, True, True)
        self.castleRightsLog = [CastleRights(self.currentCastlingRight.wks, self.currentCastlingRight.bks, self.currentCastlingRight.wqs, self.currentCastlingRight.bqs)]


        
    '''
    Takes a Move as a parameter and exectures it. Excluding castling, en-passant, pawn promotion
    '''
    def makeMove(self, move):
        self.board[move.endRow][move.endCol] = move.pieceMoved
        self.board[move.startRow][move.startCol] = "--"
        self.moveLog.append(move) #Log the move so we can undo it later
        self.whiteToMove = not self.whiteToMove #Switch turns
        if move.pieceMoved == "wK":
            self.whiteKingLocation = (move.endRow, move.endCol)
        elif move.pieceMoved == "bK":
            self.blackKingLocation = (move.endRow, move.endCol)

        #Pawn promotion
        if move.isPawnPromotion: 
            self.board[move.endRow][move.endCol] = move.pieceMoved[0] + "Q"

        #Enpassant move
        if move.isEnpassantMove:
            self.board[move.startRow][move.endCol] = "--" #Capturing the pawn
        
        #Update enpassantPossible variable
        if move.pieceMoved[1] == "P" and abs(move.startRow - move.endRow) == 2: #Only on 2 square pawn advances
            self.enpassantPossible = ((move.startRow + move.endRow)//2, move.endCol)
        else:
            self.enpassantPossible = ()

        #Castle move
        if move.isCastleMove:
            if move.endCol - move.startCol == 2: #Kingside castle
                self.board[move.endRow][move.endCol-1] = self.board[move.endRow][move.endCol+1] 
                self.board[move.endRow][move.endCol+1] = "--"
            else: #Queenside castle
                self.board[move.endRow][move.endCol+1] = self.board[move.endRow][move.endCol-2] 
                self.board[move.endRow][move.endCol-2] = "--"

        #Update castling rights - whenever it is a rook or king move
        self.updateCastleRights(move)
        self.castleRightsLog.append(CastleRights(self.currentCastlingRight.wks, self.currentCastlingRight.bks, self.currentCastlingRight.wqs, self.currentCastlingRight.bqs))


    '''
    Undo the last move made
    '''
    def undoMove(self,):
        if len(self.moveLog) != 0:
            lastMove = self.moveLog.pop()
            self.board[lastMove.startRow][lastMove.startCol] = lastMove.pieceMoved
            self.board[lastMove.endRow][lastMove.endCol] = lastMove.pieceCaptured
            self.whiteToMove = not self.whiteToMove
            if lastMove.pieceMoved == "wK":
                self.whiteKingLocation = (lastMove.startRow, lastMove.startCol)
            elif lastMove.pieceMoved == "bK":
                self.blackKingLocation = (lastMove.startRow, lastMove.startCol)

            #Undo enpassant
            if lastMove.isEnpassantMove:
                self.board[lastMove.endRow][lastMove.endCol] = "--" #Leave landing square blank
                self.board[lastMove.startRow][lastMove.endCol] = lastMove.pieceCaptured
                self.enpassantPossible = (lastMove.endRow, lastMove.endCol)
            
            #Undo a 2 square pawn advance
            if lastMove.pieceMoved[1] == "P" and abs(lastMove.startRow - lastMove.endRow) == 2:
                self.enpassantPossible = ()

            #Undo castling rights
            self.castleRightsLog.pop()
            newRights = self.castleRightsLog[-1]
            self.currentCastlingRight = CastleRights(newRights.wks, newRights.bks, newRights.wqs, newRights.bqs)

            #Undo castle move
            if lastMove.isCastleMove:
                if lastMove.endCol - lastMove.startCol == 2: #Kingside castle
                    self.board[lastMove.endRow][lastMove.endCol+1] = self.board[lastMove.endRow][lastMove.endCol-1]
                    self.board[lastMove.endRow][lastMove.endCol-1] = "--"
                else: #Queenside castle
                    self.board[lastMove.endRow][lastMove.endCol-2] = self.board[lastMove.endRow][lastMove.endCol+1]
                    self.board[lastMove.endRow][lastMove.endCol+1] = "--"
                
            self.checkmate = False
            self.stalemate = False

    '''
    Updates castle rights given the move
    '''
    def updateCastleRights(self, move):
        if move.pieceMoved == "wK":
            self.currentCastlingRight.wks = False
            self.currentCastlingRight.wqs = False
        elif move.pieceMoved == "bK":
            self.currentCastlingRight.bks = False
            self.currentCastlingRight.bqs = False
        elif move.pieceMoved == "wR":
            if move.startRow == 7:
                if move.startCol == 0: #Left Rook
                    self.currentCastlingRight.wqs = False
                elif move.startCol == 7: #Right Rook
                    self.currentCastlingRight.wks = False     
        elif move.pieceMoved == "bR":
            if move.startRow == 0:
                if move.startCol == 0: #Left Rook
                    self.currentCastlingRight.bqs = False
                elif move.startCol == 7: #Right Rook
                    self.currentCastlingRight.bks = False          


    '''
    All moves considering checks
    '''
    def getValidMoves(self):
        tempEnpassantPossible = self.enpassantPossible
        tempCastleRights = CastleRights(self.currentCastlingRight.wks, self.currentCastlingRight.bks, self.currentCastlingRight.wqs, self.currentCastlingRight.bqs)
        moves = self.getAllPossibleMoves()
        if self.whiteToMove:
            self.getCastleMoves(self.whiteKingLocation[0], self.whiteKingLocation[1], moves)
        else:
            self.getCastleMoves(self.blackKingLocation[0], self.blackKingLocation[1], moves)

        for i in range(len(moves)-1, -1, -1): #When removing from a list, go backwards through that list
            self.makeMove(moves[i])
            self.whiteToMove = not self.whiteToMove
            if self.inCheck():
                moves.remove(moves[i])
            self.whiteToMove = not self.whiteToMove
            self.undoMove()

        if len(moves) == 0: #Either chekmate of stalemate
            if self.inCheck():
                self.checkmate = True
            else:
                self.stalemate = True
        else:
            self.checkmate = False
            self.stalemate = False

        self.currentCastlingRight = tempCastleRights
        self.enpassantPossible = tempEnpassantPossible 
        return moves 

    '''
    Determines if the ccurretn player is in check
    '''
    def inCheck(self):
        if self.whiteToMove:
            return self.squareUnderAttack(self.whiteKingLocation[0], self.whiteKingLocation[1])
        else:
            return self.squareUnderAttack(self.blackKingLocation[0], self.blackKingLocation[1])


    '''
    Determines if the enemy can attack square (r, c)
    '''    
    def squareUnderAttack(self, r, c):
        self.whiteToMove = not self.whiteToMove
        oppMoves = self.getAllPossibleMoves()
        self.whiteToMove = not self.whiteToMove
        for move in oppMoves:
            if move.endRow == r and move.endCol == c:
                return True
        return False

    '''
    All moves not considering checks
    '''
    def getAllPossibleMoves(self):
        moves = []
        for r in range(DIMENSION):
            for c in range (DIMENSION):
                piece = self.board[r][c]
                color = piece[0]
                if (color == "w" and self.whiteToMove) or (color == "b" and not self.whiteToMove):
                    pieceType = piece[1]
                    self.moveFunctions[pieceType](r, c, moves)
        return moves

    '''
    Get all thw pawn moves for the lawn at (row, col) and add them to 'moves'
    '''
    def getPawnMoves(self, r, c, moves):
        
        if self.whiteToMove: #White pawn moves
            if self.board[r-1][c] == "--": #i square pawn advance
                moves.append(Move((r, c), (r-1, c), self.board))
                if r == 6 and self.board[r-2][c] == "--": #2 square pawn advance
                    moves.append(Move((r, c), (r-2, c), self.board))
            if c-1 >= 0: #Capture to the left
                if self.board[r-1][c-1][0] == "b": 
                    moves.append(Move((r, c), (r-1, c-1), self.board))
                elif (r-1, c-1) == self.enpassantPossible:
                    moves.append(Move((r, c), (r-1, c-1), self.board, isEnpassantMove=True))
            if c+1 <= 7: #Capture to the right
                if self.board[r-1][c+1][0] == "b":
                    moves.append(Move((r, c), (r-1, c+1), self.board)) 
                elif (r-1, c+1) == self.enpassantPossible:
                    moves.append(Move((r, c), (r-1, c+1), self.board, isEnpassantMove=True))

        else:  #Black pawn moves
            if self.board[r+1][c] == "--": #i square pawn advance
                moves.append(Move((r, c), (r+1, c), self.board))
                if r == 1 and self.board[r+2][c] == "--": #2 square pawn advance
                    moves.append(Move((r, c), (r+2, c), self.board))
            if c-1 >= 0: #Capture to the left
                if self.board[r+1][c-1][0] == "w": 
                    moves.append(Move((r, c), (r+1, c-1), self.board))
                elif (r+1, c-1) == self.enpassantPossible:
                    moves.append(Move((r, c), (r+1, c-1), self.board, isEnpassantMove=True))
            if c+1 <= 7: #Capture to the right
                if self.board[r+1][c+1][0] == "w":
                    moves.append(Move((r, c), (r+1, c+1), self.board))    
                elif (r+1, c+1) == self.enpassantPossible:
                    moves.append(Move((r, c), (r+1, c+1), self.board, isEnpassantMove=True))
    
    '''
    Get all the rook moves at (row, col) and add them to 'moves'
    '''
    def getRookMoves(self, r, c, moves):
        directions = ((-1, 0), (0, 1), (1, 0), (0, -1)) # N, S, E, W

        for dr, dc in directions:
            for i in range(1, 8):
                endRow = r + dr*i
                endCol = c + dc*i
                if 0 <= endRow < 8 and 0 <= endCol < 8: #On board
                    if self.board[endRow][endCol] == "--": #Empty square
                        moves.append(Move((r, c), (endRow, endCol), self.board))
                    elif self.board[endRow][endCol][0] == self.board[r][c][0]: #Same color
                        break
                    else: #Different color
                        moves.append(Move((r, c), (endRow, endCol), self.board))
                        break
                else: #Off board
                    break
    
    '''
    Get all the knight moves at (row, col) and add them to 'moves'
    '''
    def getKnightMoves(self, r, c, moves):
        directions = ((-2, 1), (-1, 2), (1, 2), (2, 1), (2, -1), (1, -2), (-1, -2), (-2, -1)) #Knight moves

        for dr, dc in directions:
            endRow = r + dr
            endCol = c + dc
            if endRow >= 0 and endRow <= 7 and endCol >= 0 and endCol <= 7 and self.board[endRow][endCol][0] != self.board[r][c][0]:
                moves.append(Move((r, c), (endRow, endCol), self.board))

    '''
    Get all the bishop moves at (row, col) and add them to 'moves'
    '''
    def getBishopMoves(self, r, c, moves):
        directions = ((-1, 1), (1, 1), (1, -1), (-1, -1)) # NE, SE, SW, NW

        for dr, dc in directions:
            for i in range(1, 8):
                endRow = r + dr*i
                endCol = c + dc*i
                if 0 <= endRow < 8 and 0 <= endCol < 8: #On board
                    if self.board[endRow][endCol] == "--": #Empty square
                        moves.append(Move((r, c), (endRow, endCol), self.board))
                    elif self.board[endRow][endCol][0] == self.board[r][c][0]: #Same color
                        break
                    else: #Different color
                        moves.append(Move((r, c), (endRow, endCol), self.board))
                        break
                else: #Off board
                    break

    '''
    Get all thw queen moves at (row, col) and add them to 'moves'
    '''
    def getQueenMoves(self, r, c, moves):
        self.getRookMoves(r, c, moves)
        self.getBishopMoves(r, c, moves)

    '''
    Get all thw king moves at (row, col) and add them to 'moves'
    '''
    def getKingMoves(self, r, c, moves):
        directions = ((-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1),  (1, 0),  (1, 1))  # All 8 directions

        for dr, dc in directions:
            endRow = r + dr
            endCol = c + dc
            if 0 <= endRow < 8 and 0 <= endCol < 8:  # On board
                endPiece = self.board[endRow][endCol]
                if endPiece == "--":  # Empty square
                    moves.append(Move((r, c), (endRow, endCol), self.board))
                elif endPiece[0] != self.board[r][c][0]:  # Enemy piece
                    moves.append(Move((r, c), (endRow, endCol), self.board))
        
    '''
    Generates all valid castle moves for the king at (r, c) and add them to the list of moves
    '''
    def getCastleMoves(self, r, c, moves):
        if self.squareUnderAttack(r, c):
            return #Can't castle while we are in check
        if (self.whiteToMove and self.currentCastlingRight.wks) or (not self.whiteToMove and self.currentCastlingRight.bks):
            self.getKingsideCastleMoves(r, c, moves)        
        if (self.whiteToMove and self.currentCastlingRight.wqs) or (not self.whiteToMove and self.currentCastlingRight.bqs):
            self.getQueensideCastleMoves(r, c, moves)  
    
    def getKingsideCastleMoves(self, r, c, moves):
        if self.board[r][c+1] == "--" and self.board[r][c+2] == "--":
            if not self.squareUnderAttack(r, c+1) and not self.squareUnderAttack(r, c+2):
                moves.append(Move((r, c), (r,c+2), self.board, isCastleMove=True))


    def getQueensideCastleMoves(self, r, c, moves):
        if self.board[r][c-1] == "--" and self.board[r][c-2] == "--" and self.board[r][c-3] == "--":
            if not self.squareUnderAttack(r, c-1) and not self.squareUnderAttack(r, c-2):
                moves.append(Move((r, c), (r,c-2), self.board, isCastleMove=True))


class CastleRights():
    def __init__(self, wks, bks, wqs, bqs):
        self.wks = wks
        self.bks = bks
        self.wqs = wqs
        self.bqs = bqs
    




class Move():
    ranksToRows = {"1": 7, "2": 6, "3": 5, "4": 4,
                   "5": 3, "6": 2, "7": 1, "8": 0}    
    rowsToRanks = {v: k for k, v in ranksToRows.items()}
    filesToCols = {"a": 0, "b": 1, "c": 2, "d": 3,
                   "e": 4, "f": 5, "g": 6, "h": 7}
    colsToFiles = {v: k for k, v in filesToCols.items()}

    def __init__(self, startSq, endSq, board, isEnpassantMove=False, isCastleMove=False):
        self.startRow = startSq[0]
        self.startCol = startSq[1]
        self.endRow = endSq[0]
        self.endCol = endSq[1]
        self.pieceMoved = board[self.startRow][self.startCol]
        self.pieceCaptured = board[self.endRow][self.endCol]
        self.isPawnPromotion = ((self.pieceMoved == "wP" and self.endRow == 0) or (self.pieceMoved == "bP" and self.endRow == 7))
        self.isEnpassantMove = isEnpassantMove
        if self.isEnpassantMove:
            self.pieceCaptured = "wP" if self.pieceMoved == "bP" else "bP"
        self.isCastleMove = isCastleMove
        self.moveID = self.startRow*1000 + self.startCol*100 + self.endRow*10 + self.endCol

    '''
    Overriding the equals method
    '''
    def __eq__(self, other):
        if isinstance(other, Move):
            return self.moveID == other.moveID
        return False

    def getChessNotation(self):
        return self.getRankFile(self.startRow, self.startCol) + self.getRankFile(self.endRow, self.endCol)

    def getRankFile(self, r, c):
        return self.colsToFiles[c] + self.rowsToRanks[r]
    


















