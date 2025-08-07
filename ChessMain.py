"""
This is our main prover file. It will be responsible for handling user input and displaying the current GameState object.
"""
from math import sqrt
import pygame as p
import ChessEngine, ChessAI

WIDTH = HEIGHT = 640
DIMENSION = 8
SQ_SIZE = HEIGHT // DIMENSION
MAX_FPS = 15
IMAGES = {}

COLOR1 = "#f0f0f0"
COLOR2 = "#4b85c4"
colors = [p.Color(COLOR1), p.Color(COLOR2)]

'''
Initialise a global dictionary of images. Thsi will be called exactly once in the main.
'''
def loadImages():
    pieces = ["wR", "wN", "wB", "wQ", "wK", "wP", "bR", "bN", "bB", "bQ", "bK", "bP"]
    for piece in pieces:
        IMAGES[piece] = p.transform.scale(p.image.load("images/" + piece + ".png"), (SQ_SIZE, SQ_SIZE))
    #Note: We can access an image by saying "IMAGES['wp']"

'''
Tha main driver for our code. Thsi will handle user input and updating the graphics
'''
def main():
    p.init()
    screen = p.display.set_mode((WIDTH, HEIGHT))
    clock = p.time.Clock()
    screen.fill(p.Color("white"))
    gs = ChessEngine.GameState()
    validMoves = gs.getValidMoves()
    moveMade = False #Flag variable for when a move is made
    animate = False #Flag variable for when to animate
    loadImages()
    running = True
    sqSelected = ()
    playerClicks = [] #Keep track fo plater clicks (two tuples: [(6, 4), (4, 4)])
    gameOver = False
    playerOne = True #If a human is playing white, then this is True, else it is False
    playerTwo = False #Same as above but for black

    while running:
        humanTurn = (gs.whiteToMove and playerOne) or (not gs.whiteToMove and playerTwo)
        for e in p.event.get():
            if e.type == p.QUIT:
                running = False

            elif e.type == p.MOUSEBUTTONDOWN:
                if not gameOver and humanTurn:
                    location = p.mouse.get_pos() #(x,y) coordinate of mouse
                    col = location[0] // SQ_SIZE
                    row = location[1] // SQ_SIZE
                    if sqSelected == (row, col): #The user clicked the same square twice
                        sqSelected = () #Deselecct
                        playerClicks = [] #Clear plater clicks
                    else:
                        sqSelected = (row, col)
                        playerClicks.append(sqSelected) #Append for both 1st and 2nd clicks
                        if len(playerClicks) == 2: 
                            move = ChessEngine.Move(playerClicks[0], playerClicks[1], gs.board)
                            for i in range(len(validMoves)):
                                if move == validMoves[i]:
                                    gs.makeMove(validMoves[i])
                                    moveMade = True
                                    animate = True
                                    sqSelected = () #Reset user clicks
                                    playerClicks = []
                            if not moveMade:
                                playerClicks = [sqSelected]

            elif e.type == p.KEYDOWN:
                if e.key == p.K_z: #Undos move
                    gs.undoMove()
                    gameOver = False
                    moveMade = True
                    animate = False
                    #gameOver = False
                
                elif e.key == p.K_r: #Resets the board
                    gs = ChessEngine.GameState()
                    validMoves = gs.getValidMoves()
                    sqSelected = ()
                    playerClicks = []
                    moveMade = False
                    animate = False
                    #gameOver = False

                elif e.key == p.K_p: #Test function
                    print(validMoves)

        #AI move-finder logic
        if not gameOver and not humanTurn and len(validMoves) != 0:
            AIMove = ChessAI.findBestMove(gs, validMoves)
            if AIMove == None:
                AIMove = ChessAI.randomAlg(validMoves)
            gs.makeMove(AIMove)
            moveMade = True
            animate = True

        if moveMade:
            if animate:
                animateMove(gs.moveLog[-1], screen, gs.board, clock)
            validMoves = gs.getValidMoves()
            moveMade = False
            animate = False

        drawGameState(screen, gs, validMoves, sqSelected)

        if gs.checkmate:
            gameOver = True
            if gs.whiteToMove:
                drawText(screen, "Black wins by checkmate")
            else:
                drawText(screen, "White wins by checkmate")
        elif gs.stalemate:
            gameOver = True
            drawText(screen, "StaleMate")
            
        clock.tick(MAX_FPS)
        p.display.flip()
'''
Highlights square selected and moves for piece selected
'''
def highlightSquares(screen, gs, validMoves, sqSelected):
    if sqSelected != ():
        r, c = sqSelected
        if gs.board[r][c][0] == ("w" if gs.whiteToMove else "b"): #sqSelected is a piece that can be moved
            #Highlight selected square
            s = p.Surface((SQ_SIZE, SQ_SIZE))
            s.set_alpha(80) #Transparency value (0 transparent; 255 opaque)
            s.fill(p.Color("black"))
            screen.blit(s, (c*SQ_SIZE, r*SQ_SIZE))

            #Highlight moves from that square
            s.set_alpha(60) #Transparency value (0 transparent; 255 opaque)
            s.fill("black")
            for move in validMoves:
                if move.startRow == r and move.startCol == c:
                    screen.blit(s, (move.endCol*SQ_SIZE, move.endRow*SQ_SIZE))

'''
Responsible for all the graphics with a current game state.
'''
def drawGameState(screen, gs, validMoves, sqSelected):
    drawBoard(screen)
    highlightSquares(screen, gs, validMoves, sqSelected)
    drawPieces(screen, gs.board)

'''
Draw the sqares on the board and highlights selected squares.
'''
def drawBoard(screen):
    for r in range(DIMENSION):
        for c in range(DIMENSION):
            color = colors[((r+c) % 2)]
            p.draw.rect(screen, color, p.Rect(c*SQ_SIZE, r*SQ_SIZE, SQ_SIZE, SQ_SIZE))

'''
Draw pieces on the board, using the current GameState.board
'''
def drawPieces(screen, board):
    for r in range(DIMENSION):
        for c in range(DIMENSION):
            piece = board[r][c]
            if piece != "--":
                screen.blit(IMAGES[piece], p.Rect(c*SQ_SIZE, r*SQ_SIZE, SQ_SIZE, SQ_SIZE))

'''
Aminates a move
'''
def animateMove(move, screen, board, clock):
    global colors
    dR = move.endRow - move.startRow
    dC = move.endCol - move.startCol
    #framesPerSquare = 10 #Frames to move one square
    #frameCount = (round(sqrt(abs(dR)**2 + abs(dC)**2))) * framesPerSquare
    frameCount = 30
    for frame in range(frameCount + 1):
        r, c = (move.startRow + dR*frame/frameCount, move.startCol + dC*frame/frameCount)
        drawBoard(screen)
        drawPieces(screen, board)

        if move.isCastleMove:
            if move.endCol - move.startCol == 2:  # Kingside
                rookStart = (move.startRow, 7)
                rookEnd = (move.startRow, 5)
            else:  # Queenside
                rookStart = (move.startRow, 0)
                rookEnd = (move.startRow, 3)

            dRookC = rookEnd[1] - rookStart[1]
            rookC = rookStart[1] + dRookC * frame / frameCount
            rookR = rookStart[0]
            # Erase old rook square
            rookColor = colors[(rookEnd[0] + rookEnd[1]) % 2]
            p.draw.rect(screen, rookColor, p.Rect(rookEnd[1] * SQ_SIZE, rookEnd[0] * SQ_SIZE, SQ_SIZE, SQ_SIZE))
        
        #Erase the piece moved from its ending square
        color = colors[(move.endRow + move.endCol) % 2]
        endSquare = p.Rect(move.endCol*SQ_SIZE, move.endRow*SQ_SIZE, SQ_SIZE, SQ_SIZE)
        p.draw.rect(screen, color, endSquare)

        if move.isCastleMove:
            screen.blit(IMAGES['wR' if move.pieceMoved == 'wK' else 'bR'], p.Rect(rookC * SQ_SIZE, rookR * SQ_SIZE, SQ_SIZE, SQ_SIZE))
    
        #Draw captures piece onto rectangle
        if move.pieceCaptured != "--":
            screen.blit(IMAGES[move.pieceCaptured], endSquare)
        #Draw the moving piece
        screen.blit(IMAGES[move.pieceMoved], p.Rect(c*SQ_SIZE, r*SQ_SIZE, SQ_SIZE, SQ_SIZE))

        p.display.flip()
        clock.tick(120) #Frames per second


def drawText(screen, text):
    # Draw semi-transparent black overlay
    overlay = p.Surface((WIDTH, HEIGHT))
    overlay.set_alpha(70)  # 0 = fully transparent, 255 = fully opaque
    overlay.fill((0, 0, 0))  # Black color
    screen.blit(overlay, (0, 0))

    font = p.font.SysFont("lucidaconsole", 42, True, False)
    text_surface = font.render(text, True, p.Color("#11289a"))
    x = WIDTH // 2 - text_surface.get_width() // 2
    y = HEIGHT // 2 - text_surface.get_height() // 2

    # Draw outline (offset in 8 directions)
    outline_color = p.Color("#ffffff")
    for dx in [-2, -1, 0, 1, 2]:
        for dy in [-2, -1, 0, 1, 2]:
            if dx != 0 or dy != 0:
                offset_surface = font.render(text, True, outline_color)
                screen.blit(offset_surface, (x + dx, y + dy))

    # Draw main text
    screen.blit(text_surface, (x, y))




if __name__ == "__main__":
    main()
